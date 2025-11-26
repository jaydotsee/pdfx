#!/usr/bin/env python3
"""
Example usage of the PDF to Markdown converter
This demonstrates various ways to use the converter
"""

from pdfx import PDFConverter
from pathlib import Path

# Example 1: Basic usage with default config
print("Example 1: Basic conversion with defaults")
print("-" * 50)
converter = PDFConverter("config.yaml")
# converter.convert("example.pdf")  # Uncomment to run

# Example 2: Convert a specific file with custom output
print("\nExample 2: Convert with custom output path")
print("-" * 50)
converter = PDFConverter("config.yaml")
# converter.convert_file(
#     input_path=Path("example.pdf"),
#     output_path=Path("./custom_output/example.md")
# )  # Uncomment to run

# Example 3: Override config programmatically
print("\nExample 3: Override config settings")
print("-" * 50)
converter = PDFConverter("config.yaml")
# Enable formula extraction
converter.config['features']['formula_enrichment'] = True
# Change output format to JSON
converter.config['output']['format'] = 'json'
# converter.convert("example.pdf")  # Uncomment to run

# Example 4: Batch process a directory
print("\nExample 4: Batch process directory")
print("-" * 50)
converter = PDFConverter("config.yaml")
# Disable structure preservation for flat output
converter.config['paths']['preserve_structure'] = False
# converter.convert("./pdfs/")  # Uncomment to run

# Example 5: Convert from URL
print("\nExample 5: Convert from URL")
print("-" * 50)
converter = PDFConverter("config.yaml")
# converter.convert("https://arxiv.org/pdf/2408.09869")  # Uncomment to run

# Example 6: Use with OCR for scanned documents
print("\nExample 6: Enable OCR for scanned PDFs")
print("-" * 50)
converter = PDFConverter("config.yaml")
converter.config['processing']['enable_ocr'] = True
converter.config['processing']['ocr_engine'] = 'easyocr'
# converter.convert("scanned_document.pdf")  # Uncomment to run

# Example 7: Extract tables with high accuracy
print("\nExample 7: High accuracy table extraction")
print("-" * 50)
converter = PDFConverter("config.yaml")
converter.config['features']['table_structure'] = True
converter.config['features']['table_mode'] = 'ACCURATE'
converter.config['features']['table_cell_matching'] = True
# converter.convert("document_with_tables.pdf")  # Uncomment to run

# Example 8: Minimal processing for speed
print("\nExample 8: Fast processing (minimal features)")
print("-" * 50)
converter = PDFConverter("config.yaml")
converter.config['features']['table_structure'] = False
converter.config['features']['code_enrichment'] = False
converter.config['features']['formula_enrichment'] = False
converter.config['processing']['page_batch_size'] = 8
# converter.convert("simple_document.pdf")  # Uncomment to run

print("\nTo run these examples:")
print("1. Uncomment the converter.convert() lines")
print("2. Replace example filenames with your actual files")
print("3. Run: python example_usage.py")
