"""
PDF to Markdown converter using Docling
Optimized for Apple Silicon with MLX acceleration
"""

import logging
import sys
from pathlib import Path
from typing import Optional, Tuple

from docling.datamodel.base_models import InputFormat
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling_core.types.doc.base import ImageRefMode
from docling.pipeline.vlm_pipeline import VlmPipeline
from docling.datamodel.pipeline_options import (
    VlmPipelineOptions,
    PdfPipelineOptions,
    TableFormerMode,
    EasyOcrOptions,
    RapidOcrOptions,
    TesseractOcrOptions,
)
from docling.datamodel import vlm_model_specs
from docling.datamodel.settings import settings

from .config import Config

logger = logging.getLogger(__name__)


class PDFConverter:
    """PDF to Markdown converter with configurable options"""

    def __init__(self, config: Config):
        """Initialize converter with configuration

        Args:
            config: Configuration instance
        """
        self.config = config
        self.converter = None
        self._models_logged = False

    def get_vlm_model(self):
        """Get VLM model specification based on config"""
        model_type = self.config.get('model', 'vlm_model', default='SMOLDOCLING_MLX')

        # Map of available models - only include models that exist in vlm_model_specs
        model_map = {}

        # Try to add each model if it exists
        if hasattr(vlm_model_specs, 'SMOLDOCLING_MLX'):
            model_map['SMOLDOCLING_MLX'] = vlm_model_specs.SMOLDOCLING_MLX
        if hasattr(vlm_model_specs, 'GRANITEDOCLING_MLX'):
            model_map['GRANITEDOCLING_MLX'] = vlm_model_specs.GRANITEDOCLING_MLX
        if hasattr(vlm_model_specs, 'SMOLDOCLING'):
            model_map['SMOLDOCLING'] = vlm_model_specs.SMOLDOCLING
        if hasattr(vlm_model_specs, 'GRANITEDOCLING'):
            model_map['GRANITEDOCLING'] = vlm_model_specs.GRANITEDOCLING

        # Log available models on first use
        if not self._models_logged:
            logger.info(f"Available VLM models: {', '.join(model_map.keys())}")
            self._models_logged = True

        # Get the requested model or use the first available
        if model_type in model_map:
            logger.info(f"Using VLM model: {model_type}")
            return model_map[model_type]
        else:
            # Fall back to first available model
            if model_map:
                fallback = list(model_map.keys())[0]
                logger.warning(f"Model '{model_type}' not available. Using '{fallback}' instead.")
                return model_map[fallback]
            else:
                raise RuntimeError("No VLM models available in vlm_model_specs")

    def get_ocr_options(self):
        """Get OCR options based on config"""
        if not self.config.get('processing', 'enable_ocr', default=False):
            return None

        ocr_engine = self.config.get('processing', 'ocr_engine', default='easyocr')

        if ocr_engine == 'easyocr':
            return EasyOcrOptions()
        elif ocr_engine == 'rapidocr':
            return RapidOcrOptions()
        elif ocr_engine == 'tesseract':
            return TesseractOcrOptions()
        else:
            logger.warning(f"Unknown OCR engine: {ocr_engine}, using EasyOCR")
            return EasyOcrOptions()

    def setup_converter(self):
        """Set up the document converter with configured options"""
        self.config.setup_environment()

        # Set page batch size
        page_batch_size = self.config.get('processing', 'page_batch_size', default=4)
        settings.perf.page_batch_size = page_batch_size

        pipeline_type = self.config.get('model', 'pipeline_type', default='vlm')

        if pipeline_type == 'vlm':
            self._setup_vlm_pipeline()
        else:
            self._setup_standard_pipeline()

        logger.info("Converter initialized successfully")

    def _setup_vlm_pipeline(self):
        """Set up VLM pipeline (faster, end-to-end, fewer features)"""
        # Create VLM pipeline options
        vlm_options = VlmPipelineOptions(
            vlm_options=self.get_vlm_model(),
        )

        # VLM pipeline processes documents end-to-end and doesn't support
        # many standard pipeline features like OCR, table structure, etc.
        features = self.config.data.get('features', {})

        # Log warning if incompatible features are enabled
        incompatible_features = []
        if self.config.get('processing', 'enable_ocr', default=False):
            incompatible_features.append('OCR')
        if features.get('table_structure', True):
            incompatible_features.append('table_structure')
        if features.get('code_enrichment', False):
            incompatible_features.append('code_enrichment')
        if features.get('formula_enrichment', False):
            incompatible_features.append('formula_enrichment')
        if features.get('picture_classification', False):
            incompatible_features.append('picture_classification')
        if features.get('picture_description', False):
            incompatible_features.append('picture_description')

        if incompatible_features:
            logger.warning(
                f"VLM pipeline does not support: {', '.join(incompatible_features)}. "
                f"These settings will be ignored. Use 'standard' pipeline_type for full features."
            )

        # Create converter with VLM pipeline
        self.converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(
                    pipeline_cls=VlmPipeline,
                    pipeline_options=vlm_options,
                )
            }
        )
        logger.info("Using VLM pipeline (fast, end-to-end)")

    def _setup_standard_pipeline(self):
        """Set up standard pipeline (slower, full feature support)"""
        # Create PDF pipeline options
        pipeline_options = PdfPipelineOptions()

        # OCR configuration
        ocr_options = self.get_ocr_options()
        if ocr_options:
            pipeline_options.do_ocr = True
            pipeline_options.ocr_options = ocr_options

        # Table structure configuration
        features = self.config.data.get('features', {})
        pipeline_options.do_table_structure = features.get('table_structure', True)

        if pipeline_options.do_table_structure:
            pipeline_options.table_structure_options.do_cell_matching = features.get('table_cell_matching', True)

            # Set table mode
            table_mode = features.get('table_mode', 'ACCURATE')
            if table_mode == 'FAST':
                pipeline_options.table_structure_options.mode = TableFormerMode.FAST
            else:
                pipeline_options.table_structure_options.mode = TableFormerMode.ACCURATE

        # Code enrichment
        pipeline_options.do_code_enrichment = features.get('code_enrichment', False)

        # Formula enrichment
        pipeline_options.do_formula_enrichment = features.get('formula_enrichment', False)

        # Picture configuration
        output_config = self.config.data.get('output', {})
        if features.get('picture_classification', False) or output_config.get('include_images', True):
            pipeline_options.generate_picture_images = True
            pipeline_options.images_scale = output_config.get('image_scale', 2.0)

        if features.get('picture_classification', False):
            pipeline_options.do_picture_classification = True

        # Picture description
        if features.get('picture_description', False):
            pipeline_options.do_picture_description = True

        # Remote services
        pipeline_options.enable_remote_services = self.config.get('advanced', 'enable_remote_services', default=False)

        # Create converter with standard pipeline
        self.converter = DocumentConverter(
            format_options={
                InputFormat.PDF: PdfFormatOption(
                    pipeline_options=pipeline_options,
                )
            }
        )
        logger.info("Using standard pipeline (full features)")

    def convert_file(self, input_path: Path, output_path: Optional[Path] = None) -> bool:
        """Convert a single PDF file

        Args:
            input_path: Path to PDF file or URL
            output_path: Optional output path. If None, uses config output directory

        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Converting: {input_path}")

            # Get max pages and file size limits
            max_pages = self.config.get('processing', 'max_pages', default=0)
            max_file_size_mb = self.config.get('processing', 'max_file_size_mb', default=0)

            # Build convert kwargs - only include limits if they're set
            convert_kwargs = {'source': str(input_path)}

            if max_pages > 0:
                convert_kwargs['max_num_pages'] = max_pages

            if max_file_size_mb > 0:
                convert_kwargs['max_file_size'] = max_file_size_mb * 1024 * 1024

            # Convert the document
            result = self.converter.convert(**convert_kwargs)

            doc = result.document

            # Get output format(s) - can be a string or list
            output_formats = self.config.get('output', 'format', default='markdown')
            if isinstance(output_formats, str):
                output_formats = [output_formats]

            # Extension mapping
            ext_map = {
                'markdown': '.md',
                'json': '.json',
                'html': '.html',
                'doctags': '.doctags'
            }

            # Determine base output directory
            if output_path is None:
                output_dir = Path(self.config.get('paths', 'output', default='./output'))
                output_dir.mkdir(parents=True, exist_ok=True)
            else:
                output_dir = output_path.parent

            # Export to each format
            output_paths = []
            for output_format in output_formats:
                # Generate output filename based on format
                ext = ext_map.get(output_format, '.md')

                if output_path is None:
                    format_output_path = output_dir / f"{input_path.stem}{ext}"
                else:
                    # If specific output path given, only use for first format
                    # For additional formats, change extension
                    format_output_path = output_path.with_suffix(ext)

                # Export based on format
                content = self._export_document(doc, output_format)

                # Write output
                format_output_path.parent.mkdir(parents=True, exist_ok=True)
                with open(format_output_path, 'w', encoding='utf-8') as f:
                    f.write(content)

                output_paths.append(format_output_path)
                logger.info(f"✓ Exported {output_format}: {format_output_path}")

            logger.info(f"✓ Converted successfully to {len(output_paths)} format(s)")
            return True

        except Exception as e:
            logger.error(f"✗ Error converting {input_path}: {e}")

            if not self.config.get('advanced', 'continue_on_error', default=True):
                raise

            return False

    def _export_document(self, doc, output_format: str = None) -> str:
        """Export document to specified format

        Args:
            doc: Docling document object
            output_format: Format to export to (markdown, json, html, doctags)
                          If None, uses config default

        Returns:
            Exported content as string
        """
        if output_format is None:
            output_format = self.config.get('output', 'format', default='markdown')

        if output_format == 'markdown':
            # Get image mode from config
            image_mode_str = self.config.get('output', 'image_mode', default='embedded')

            # Convert string to ImageRefMode enum
            if image_mode_str.lower() == 'embedded':
                image_mode = ImageRefMode.EMBEDDED
            else:
                image_mode = ImageRefMode.REFERENCED

            logger.info(f"Exporting markdown with image_mode={image_mode}")
            return doc.export_to_markdown(image_mode=image_mode)

        elif output_format == 'json':
            json_options = self.config.data.get('export', {}).get('json', {})
            indent = json_options.get('indent', 2)
            import json
            return json.dumps(
                doc.export_to_dict(),
                indent=indent,
                ensure_ascii=False
            )

        elif output_format == 'html':
            return doc.export_to_html()

        elif output_format == 'doctags':
            return doc.export_to_doctags()

        else:
            logger.warning(f"Unknown format: {output_format}, using markdown")
            # Use embedded mode as default fallback
            return doc.export_to_markdown(image_mode=ImageRefMode.EMBEDDED)

    def convert_directory(self, input_dir: Path) -> Tuple[int, int]:
        """Convert all PDFs in a directory

        Args:
            input_dir: Directory containing PDF files

        Returns:
            Tuple of (success_count, fail_count)
        """
        include_patterns = self.config.get('batch', 'include_patterns', default=['*.pdf', '*.PDF'])
        exclude_patterns = self.config.get('batch', 'exclude_patterns', default=['.*'])
        recursive = self.config.get('batch', 'recursive', default=True)

        # Find all PDF files
        pdf_files = []

        if recursive:
            for pattern in include_patterns:
                pdf_files.extend(input_dir.rglob(pattern))
        else:
            for pattern in include_patterns:
                pdf_files.extend(input_dir.glob(pattern))

        # Filter out excluded patterns
        for exclude in exclude_patterns:
            if recursive:
                excluded = set(input_dir.rglob(exclude))
            else:
                excluded = set(input_dir.glob(exclude))
            pdf_files = [f for f in pdf_files if f not in excluded]

        pdf_files = sorted(set(pdf_files))

        if not pdf_files:
            logger.warning(f"No PDF files found in {input_dir}")
            return 0, 0

        logger.info(f"Found {len(pdf_files)} PDF file(s) to convert")

        # Convert each file
        success_count = 0
        fail_count = 0

        for pdf_file in pdf_files:
            # Determine output path preserving structure if configured
            if self.config.get('paths', 'preserve_structure', default=True):
                rel_path = pdf_file.relative_to(input_dir)
                output_subdir = Path(self.config.get('paths', 'output', default='./output')) / rel_path.parent
                output_path = output_subdir / f"{pdf_file.stem}.md"
            else:
                output_path = None

            if self.convert_file(pdf_file, output_path):
                success_count += 1
            else:
                fail_count += 1

        return success_count, fail_count

    def prompt_output_location(self, input_path: Path) -> Path:
        """Prompt user for output location with menu

        Args:
            input_path: Input file or directory path

        Returns:
            Selected output directory path
        """
        print("\n" + "=" * 60)
        print("📁 Select output location:")
        print("=" * 60)

        # Build menu options
        options = [
            ("Default (~/Downloads/)", Path.home() / "Downloads" / "pdf-conversions"),
            ("Current directory (./output)", Path.cwd() / "output"),
            ("Same directory as source", input_path.parent if input_path.is_file() else input_path),
            ("Desktop (~/Desktop/)", Path.home() / "Desktop" / "pdf-conversions"),
            ("Custom path...", None),
        ]

        # Display menu
        for i, (label, path) in enumerate(options, 1):
            if path:
                print(f"{i}. {label}")
                print(f"   → {path}")
            else:
                print(f"{i}. {label}")

        print("=" * 60)

        # Get user choice
        while True:
            try:
                choice = input("Enter your choice (1-5) or press Enter for default: ").strip()

                # Default to option 1
                if not choice:
                    choice = "1"

                choice_num = int(choice)

                if 1 <= choice_num <= len(options):
                    selected_label, selected_path = options[choice_num - 1]

                    # Handle custom path
                    if selected_path is None:
                        custom_path = input("Enter custom output path: ").strip()
                        if not custom_path:
                            print("❌ No path entered. Using default.")
                            selected_path = options[0][1]
                        else:
                            selected_path = Path(custom_path).expanduser()

                    print(f"✅ Selected: {selected_label}")
                    print(f"   Output will be saved to: {selected_path}\n")
                    return selected_path
                else:
                    print(f"❌ Please enter a number between 1 and {len(options)}")

            except ValueError:
                print("❌ Invalid input. Please enter a number.")
            except KeyboardInterrupt:
                print("\n\n⚠️  Cancelled by user")
                sys.exit(130)

    def convert(self, input_source: Optional[str] = None, output_override: Optional[str] = None,
                interactive: bool = False) -> bool:
        """Main conversion method

        Args:
            input_source: Input PDF file, directory, or URL. If None, uses config
            output_override: Override output directory from config
            interactive: If True, prompts for output location

        Returns:
            True if successful, False otherwise
        """
        # Set up converter
        if self.converter is None:
            self.setup_converter()

        # Determine input source
        if input_source is None:
            input_source = self.config.get('paths', 'input', default='')

        if not input_source:
            logger.error("No input source specified")
            return False

        # Expand user path
        input_path = Path(input_source).expanduser()

        # Check if URL
        if input_source.startswith(('http://', 'https://')):
            logger.info(f"Converting from URL: {input_source}")
            # For URLs, still prompt if interactive and no output override
            if interactive and not output_override:
                output_dir = self.prompt_output_location(Path("downloaded.pdf"))
                self.config.set('paths', 'output', value=str(output_dir))
            return self.convert_file(Path(input_source))

        # Handle output location
        if interactive and not output_override:
            output_dir = self.prompt_output_location(input_path)
            self.config.set('paths', 'output', value=str(output_dir))

        # Check if file or directory
        if input_path.is_file():
            return self.convert_file(input_path)
        elif input_path.is_dir():
            success, fail = self.convert_directory(input_path)
            logger.info(f"\n{'=' * 50}")
            logger.info(f"Conversion complete: {success} succeeded, {fail} failed")
            logger.info(f"{'=' * 50}")
            return success > 0
        else:
            logger.error(f"Input not found: {input_path}")
            return False
