"""
Environment verification tests - test harness for installation verification
"""

import sys
import pytest


def test_python_version():
    """Verify Python version is compatible"""
    version = sys.version_info
    assert version.major == 3, "Python 3 is required"
    assert 10 <= version.minor <= 12, f"Python 3.10-3.12 required, got {version.major}.{version.minor}"


def test_import_docling():
    """Verify Docling is installed"""
    try:
        import docling
        assert hasattr(docling, '__version__')
    except ImportError as e:
        pytest.fail(f"Docling not installed: {e}")


def test_import_mlx_vlm():
    """Verify MLX-VLM is installed (for Apple Silicon)"""
    try:
        import mlx_vlm
    except ImportError:
        pytest.skip("MLX-VLM not installed (required for Apple Silicon optimization)")


def test_import_yaml():
    """Verify PyYAML is installed"""
    try:
        import yaml
        assert hasattr(yaml, 'safe_load')
    except ImportError as e:
        pytest.fail(f"PyYAML not installed: {e}")


def test_import_pdfx():
    """Verify pdfx package can be imported"""
    try:
        import pdfx
        assert hasattr(pdfx, '__version__')
        assert hasattr(pdfx, 'Config')
        assert hasattr(pdfx, 'PDFConverter')
    except ImportError as e:
        pytest.fail(f"pdfx package not installed correctly: {e}")


def test_vlm_models_available():
    """Check if VLM models are available"""
    try:
        from docling.datamodel import vlm_model_specs

        available_models = []
        if hasattr(vlm_model_specs, 'SMOLDOCLING_MLX'):
            available_models.append('SMOLDOCLING_MLX')
        if hasattr(vlm_model_specs, 'GRANITEDOCLING_MLX'):
            available_models.append('GRANITEDOCLING_MLX')

        assert len(available_models) > 0, "No VLM models available. Install mlx-vlm: uv pip install mlx-vlm"
        print(f"\nAvailable VLM models: {', '.join(available_models)}")

    except ImportError as e:
        pytest.fail(f"Cannot import VLM model specs: {e}")


def test_config_creation():
    """Verify Config can be instantiated"""
    from pdfx import Config

    config = Config(config_path="nonexistent.yaml")
    assert config.data is not None
    assert isinstance(config.data, dict)


def test_converter_creation():
    """Verify PDFConverter can be instantiated"""
    from pdfx import Config, PDFConverter

    config = Config(config_path="nonexistent.yaml")
    converter = PDFConverter(config)

    assert converter is not None
    assert converter.config is not None
