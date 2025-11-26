"""
Configuration management for PDF to Markdown converter
"""

import logging
import os
from pathlib import Path
from typing import Optional
import yaml

logger = logging.getLogger(__name__)


class Config:
    """Configuration manager for PDF converter"""

    def __init__(self, config_path: Optional[str] = None):
        """Initialize configuration

        Args:
            config_path: Path to YAML config file. If None, searches for config.yaml
        """
        self.config_path = config_path
        self.data = self.load_config()

    def load_config(self) -> dict:
        """Load configuration from YAML file or return defaults"""
        # Search for config file
        config_file = self._find_config_file()

        if config_file and config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    config = yaml.safe_load(f)
                logger.info(f"Loaded configuration from {config_file}")
                return config
            except Exception as e:
                logger.error(f"Error loading config: {e}")
                logger.info("Using default configuration")
                return self.get_default_config()
        else:
            if self.config_path:
                logger.warning(f"Config file {self.config_path} not found. Using defaults.")
            return self.get_default_config()

    def _find_config_file(self) -> Optional[Path]:
        """Find config file in standard locations"""
        if self.config_path:
            return Path(self.config_path)

        # Search in current directory and package directory
        search_paths = [
            Path.cwd() / "config.yaml",
            Path(__file__).parent.parent.parent / "config.yaml",
        ]

        for path in search_paths:
            if path.exists():
                return path

        return None

    def get_default_config(self) -> dict:
        """Return default configuration optimized for Apple Silicon"""
        return {
            'model': {
                'type': 'SMOLDOCLING_MLX',
                'framework': 'MLX',
                'pipeline_type': 'vlm',
                'vlm_model': 'SMOLDOCLING_MLX'
            },
            'paths': {
                'input': '',
                'output': './output',
                'preserve_structure': True
            },
            'output': {
                'format': 'markdown',
                'include_images': True,
                'image_mode': 'referenced',
                'image_format': 'png',
                'image_scale': 2.0
            },
            'processing': {
                'enable_ocr': False,
                'ocr_engine': 'easyocr',
                'page_batch_size': 4,
                'max_pages': 0,
                'max_file_size_mb': 0,
                'cpu_threads': 0
            },
            'features': {
                'table_structure': True,
                'table_cell_matching': True,
                'table_mode': 'ACCURATE',
                'code_enrichment': False,
                'formula_enrichment': False,
                'picture_classification': False,
                'picture_description': False
            },
            'advanced': {
                'enable_remote_services': False,
                'artifacts_path': '',
                'verbose': False,
                'continue_on_error': True
            },
            'batch': {
                'max_workers': 1,
                'include_patterns': ['*.pdf', '*.PDF'],
                'exclude_patterns': ['.*', '*~'],
                'recursive': True
            },
            'export': {
                'markdown': {
                    'page_breaks': False,
                    'image_width': ''
                },
                'json': {
                    'indent': 2,
                    'include_metadata': True
                },
                'html': {
                    'include_styles': True,
                    'theme': 'light'
                }
            }
        }

    def setup_environment(self):
        """Set up environment variables from config"""
        # Set CPU threads
        cpu_threads = self.data.get('processing', {}).get('cpu_threads', 0)
        if cpu_threads > 0:
            os.environ['OMP_NUM_THREADS'] = str(cpu_threads)

        # Set artifacts path if specified
        artifacts_path = self.data.get('advanced', {}).get('artifacts_path', '')
        if artifacts_path:
            os.environ['DOCLING_ARTIFACTS_PATH'] = artifacts_path

        # Set logging level
        if self.data.get('advanced', {}).get('verbose', False):
            logging.getLogger().setLevel(logging.DEBUG)

    def get(self, *keys, default=None):
        """Get nested config value

        Args:
            *keys: Nested keys to traverse
            default: Default value if key not found

        Returns:
            Config value or default

        Example:
            config.get('processing', 'page_batch_size', default=4)
        """
        value = self.data
        for key in keys:
            if isinstance(value, dict):
                value = value.get(key)
                if value is None:
                    return default
            else:
                return default
        return value

    def set(self, *keys, value):
        """Set nested config value

        Args:
            *keys: Nested keys to traverse
            value: Value to set

        Example:
            config.set('processing', 'page_batch_size', value=8)
        """
        if not keys:
            return

        current = self.data
        for key in keys[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]

        current[keys[-1]] = value

    def __getitem__(self, key):
        """Allow dict-like access"""
        return self.data[key]

    def __setitem__(self, key, value):
        """Allow dict-like setting"""
        self.data[key] = value
