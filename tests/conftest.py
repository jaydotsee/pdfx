"""
Pytest configuration and fixtures
"""

import pytest
from pathlib import Path
from pdfx import Config


@pytest.fixture
def default_config():
    """Provide a default configuration for tests"""
    return Config(config_path="nonexistent.yaml")


@pytest.fixture
def temp_output_dir(tmp_path):
    """Provide a temporary output directory"""
    output_dir = tmp_path / "output"
    output_dir.mkdir()
    return output_dir
