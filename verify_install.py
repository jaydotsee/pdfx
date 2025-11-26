#!/usr/bin/env python3
"""
Installation verification script for pdfx

Run this script after installation to verify your environment is configured correctly.

Usage:
    python verify_install.py
"""

import sys
import os


def print_header(text):
    """Print a formatted header"""
    print(f"\n{'=' * 60}")
    print(f"  {text}")
    print(f"{'=' * 60}")


def check_item(description, success, details=""):
    """Print a check result"""
    status = "✓" if success else "✗"
    color = "\033[92m" if success else "\033[91m"  # Green or red
    reset = "\033[0m"
    print(f"{color}{status}{reset} {description}")
    if details:
        print(f"  → {details}")
    return success


def main():
    """Run verification checks"""
    print_header("pdfx Installation Verification")

    all_passed = True

    # Check Python version
    print_header("Python Environment")
    version = sys.version_info
    python_ok = version.major == 3 and 10 <= version.minor <= 12
    all_passed &= check_item(
        "Python version",
        python_ok,
        f"Python {version.major}.{version.minor}.{version.micro} " +
        ("(compatible)" if python_ok else "(incompatible - need 3.10-3.12)")
    )

    # Check dependencies
    print_header("Core Dependencies")

    try:
        import docling
        all_passed &= check_item(
            "Docling",
            True,
            f"version {getattr(docling, '__version__', 'unknown')}"
        )
    except ImportError as e:
        all_passed &= check_item("Docling", False, f"Not installed: {e}")

    try:
        import yaml
        all_passed &= check_item("PyYAML", True, "Installed")
    except ImportError as e:
        all_passed &= check_item("PyYAML", False, f"Not installed: {e}")

    # Check optional dependencies
    print_header("Optional Dependencies (Apple Silicon)")

    try:
        import mlx_vlm
        all_passed &= check_item("MLX-VLM", True, "Installed (Apple Silicon acceleration enabled)")
    except ImportError:
        check_item("MLX-VLM", False, "Not installed (Apple Silicon acceleration disabled)")
        print("  → To install: uv pip install mlx-vlm")

    # Check pdfx package
    print_header("pdfx Package")

    try:
        import pdfx
        version = getattr(pdfx, '__version__', 'unknown')
        all_passed &= check_item(
            "pdfx import",
            True,
            f"version {version}"
        )

        # Check package components
        has_config = hasattr(pdfx, 'Config')
        has_converter = hasattr(pdfx, 'PDFConverter')

        all_passed &= check_item("Config class", has_config)
        all_passed &= check_item("PDFConverter class", has_converter)

    except ImportError as e:
        all_passed &= check_item("pdfx import", False, f"Not installed: {e}")
        print("\n  → To install in development mode:")
        print("     uv pip install -e .")

    # Check VLM models
    print_header("VLM Models")

    try:
        from docling.datamodel import vlm_model_specs

        models = []
        if hasattr(vlm_model_specs, 'SMOLDOCLING_MLX'):
            models.append('SMOLDOCLING_MLX')
        if hasattr(vlm_model_specs, 'GRANITEDOCLING_MLX'):
            models.append('GRANITEDOCLING_MLX')
        if hasattr(vlm_model_specs, 'SMOLDOCLING'):
            models.append('SMOLDOCLING')
        if hasattr(vlm_model_specs, 'GRANITEDOCLING'):
            models.append('GRANITEDOCLING')

        has_mlx_models = any('MLX' in m for m in models)
        all_passed &= check_item(
            "VLM models available",
            len(models) > 0,
            f"{len(models)} model(s): {', '.join(models)}"
        )

        if has_mlx_models:
            check_item("MLX models", True, "Apple Silicon optimized models available")

    except ImportError as e:
        all_passed &= check_item("VLM models", False, f"Cannot check: {e}")

    # Check CLI command
    print_header("CLI Command")

    try:
        from pdfx.cli import main as cli_main
        all_passed &= check_item("CLI entry point", True, "pdfx command available")
    except ImportError as e:
        all_passed &= check_item("CLI entry point", False, f"Not available: {e}")

    # Check configuration
    print_header("Configuration")

    config_paths = [
        "config.yaml",
        "examples/config.yaml",
        "config.yaml.example"
    ]

    config_found = False
    for path in config_paths:
        if os.path.exists(path):
            check_item(f"Config file: {path}", True, "Found")
            config_found = True
            break

    if not config_found:
        check_item("Config file", False, "Not found. Copy examples/config.yaml or config.yaml.example")

    # Test configuration loading
    try:
        from pdfx import Config
        config = Config(config_path="nonexistent.yaml")
        check_item("Config loading", True, "Default config works")
    except Exception as e:
        all_passed &= check_item("Config loading", False, f"Error: {e}")

    # Final summary
    print_header("Summary")

    if all_passed:
        print("\033[92m✓ All checks passed! Your environment is correctly configured.\033[0m")
        print("\nYou can now use pdfx:")
        print("  pdfx document.pdf")
        print("  pdfx --help")
        return 0
    else:
        print("\033[91m✗ Some checks failed. Please review the issues above.\033[0m")
        print("\nCommon fixes:")
        print("  • Install dependencies: uv pip install -e .")
        print("  • Install MLX for Apple Silicon: uv pip install mlx-vlm")
        print("  • Check Python version: python --version (need 3.10-3.12)")
        return 1


if __name__ == '__main__':
    sys.exit(main())
