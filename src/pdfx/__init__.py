"""
PDF to Markdown Converter

A Python CLI tool for converting PDF documents to Markdown using Docling,
optimized for Apple Silicon with MLX acceleration.
"""

__version__ = "0.1.0"

from .config import Config
from .converter import PDFConverter

__all__ = ["Config", "PDFConverter", "__version__"]
