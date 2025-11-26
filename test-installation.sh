#!/bin/bash
# Quick test script for interactive mode

echo "==================================="
echo "pdfx Interactive Mode Test"
echo "==================================="
echo ""

# Check if pdfx is available
if command -v pdfx &> /dev/null; then
    echo "✅ pdfx is installed and available in PATH"
    echo ""

    # Show help
    echo "Available commands:"
    echo "  pdfx --help          # Show all options"
    echo "  pdfx file.pdf        # Convert with default settings"
    echo "  pdfx file.pdf -i     # Interactive mode (choose output)"
    echo "  pdfx --list-models   # Show available VLM models"
    echo ""

    # Try listing models
    echo "Available VLM models:"
    pdfx --list-models

else
    echo "❌ pdfx not found in PATH"
    echo ""
    echo "To install:"
    echo "  chmod +x pdfx.py"
    echo "  ln -s \"\$(pwd)/pdfx.py\" .venv/bin/pdfx"
    echo ""
    echo "Then reactivate your virtual environment:"
    echo "  deactivate && source .venv/bin/activate"
fi

echo ""
echo "==================================="
echo "Test your installation:"
echo "==================================="
echo ""
echo "1. Interactive mode test:"
echo "   pdfx sample.pdf -i"
echo ""
echo "2. Quick conversion:"
echo "   pdfx sample.pdf"
echo ""
echo "3. Verbose mode:"
echo "   pdfx sample.pdf -v"
echo ""
