"""
Tests for configuration module
"""

import pytest
from pathlib import Path
from pdfx.config import Config


def test_default_config():
    """Test default configuration creation"""
    config = Config(config_path="nonexistent.yaml")

    assert config.data is not None
    assert 'model' in config.data
    assert 'paths' in config.data
    assert 'output' in config.data
    assert 'processing' in config.data


def test_config_get():
    """Test nested config value retrieval"""
    config = Config(config_path="nonexistent.yaml")

    # Test nested get
    page_batch_size = config.get('processing', 'page_batch_size', default=4)
    assert page_batch_size == 4

    # Test missing key with default
    missing = config.get('nonexistent', 'key', default='default_value')
    assert missing == 'default_value'


def test_config_set():
    """Test nested config value setting"""
    config = Config(config_path="nonexistent.yaml")

    # Test setting value
    config.set('processing', 'page_batch_size', value=8)
    assert config.get('processing', 'page_batch_size') == 8


def test_config_dict_access():
    """Test dict-like access to config"""
    config = Config(config_path="nonexistent.yaml")

    # Test dict-like get
    assert 'model' in config.data
    assert config['model'] is not None

    # Test dict-like set
    config['test_key'] = 'test_value'
    assert config['test_key'] == 'test_value'
