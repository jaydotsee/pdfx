"""
Command-line interface for PDF to Markdown converter
"""

import argparse
import logging
import sys

from docling.datamodel import vlm_model_specs

from .config import Config
from .converter import PDFConverter

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def list_models():
    """List available VLM models"""
    print("Available VLM models:")
    models = []
    if hasattr(vlm_model_specs, 'SMOLDOCLING_MLX'):
        models.append("  - SMOLDOCLING_MLX (recommended for Apple Silicon)")
    if hasattr(vlm_model_specs, 'GRANITEDOCLING_MLX'):
        models.append("  - GRANITEDOCLING_MLX")
    if hasattr(vlm_model_specs, 'SMOLDOCLING'):
        models.append("  - SMOLDOCLING")
    if hasattr(vlm_model_specs, 'GRANITEDOCLING'):
        models.append("  - GRANITEDOCLING")

    if models:
        for model in models:
            print(model)
    else:
        print("  No VLM models found!")
        print("  Make sure mlx-vlm is installed: uv pip install mlx-vlm")


def main():
    """Main entry point for CLI"""
    parser = argparse.ArgumentParser(
        prog='pdfx',
        description='Convert PDF documents to Markdown using Docling',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  pdfx document.pdf                    # Convert single file
  pdfx document.pdf -i                 # Interactive mode (prompts for output)
  pdfx ~/Documents/pdfs/               # Convert directory
  pdfx https://arxiv.org/pdf/2408.09869  # Convert from URL
  pdfx document.pdf --config custom.yaml # Use custom config
  pdfx document.pdf --output ./results   # Specify output directory
  pdfx --list-models                   # Show available VLM models
        """
    )

    parser.add_argument(
        'input',
        nargs='?',
        help='Input PDF file, directory, or URL'
    )

    parser.add_argument(
        '-c', '--config',
        default='config.yaml',
        help='Path to config file (default: config.yaml)'
    )

    parser.add_argument(
        '-o', '--output',
        help='Output directory (overrides config)'
    )

    parser.add_argument(
        '-f', '--format',
        choices=['markdown', 'json', 'html', 'doctags'],
        help='Output format (overrides config)'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    parser.add_argument(
        '-i', '--interactive',
        action='store_true',
        help='Prompt for output location (shows menu)'
    )

    parser.add_argument(
        '--list-models',
        action='store_true',
        help='List available VLM models and exit'
    )

    args = parser.parse_args()

    # Handle --list-models
    if args.list_models:
        list_models()
        return 0

    # Create config
    try:
        config = Config(args.config)
    except Exception as e:
        logger.error(f"Failed to load configuration: {e}")
        return 1

    # Create converter
    try:
        converter = PDFConverter(config)
    except Exception as e:
        logger.error(f"Failed to initialize converter: {e}")
        return 1

    # Override config with command-line arguments
    if args.output:
        config.set('paths', 'output', value=args.output)

    if args.format:
        config.set('output', 'format', value=args.format)

    if args.verbose:
        config.set('advanced', 'verbose', value=True)
        logging.getLogger().setLevel(logging.DEBUG)

    # Get input source
    input_source = args.input

    # If no input provided, check config
    if not input_source:
        input_source = config.get('paths', 'input', default='')

    if not input_source:
        parser.print_help()
        print("\n❌ Error: No input source specified")
        print("   Provide input via command line or set 'paths.input' in config.yaml")
        return 1

    # Run conversion
    try:
        success = converter.convert(input_source, output_override=args.output, interactive=args.interactive)
        return 0 if success else 1
    except KeyboardInterrupt:
        logger.info("\n\nConversion interrupted by user")
        return 130
    except Exception as e:
        logger.error(f"Conversion failed: {e}", exc_info=args.verbose)
        return 1


if __name__ == '__main__':
    sys.exit(main())
