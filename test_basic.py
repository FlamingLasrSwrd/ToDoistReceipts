"""
Basic tests for the Todoist Task Printer application.
"""

import pytest
import os
import sys
from unittest.mock import Mock, patch

# Add the current directory to the path so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_config_import():
    """Test that config.py can be imported without errors."""
    try:
        import config
        assert hasattr(config, 'todoistApiToken')
        assert hasattr(config, 'printEnabled')
        assert hasattr(config, 'dpi')
        print("✓ Config module imports successfully")
    except ImportError as e:
        pytest.fail(f"Failed to import config: {e}")

def test_config_values():
    """Test that config has expected default values."""
    import config
    
    # Test that required config values exist
    assert isinstance(config.printEnabled, bool)
    assert isinstance(config.dpi, int)
    assert isinstance(config.pageSize, tuple)
    assert len(config.pageSize) == 2
    assert all(isinstance(x, int) for x in config.pageSize)
    
    print("✓ Config values are properly typed")

def test_environment_variable_loading():
    """Test that environment variables are loaded correctly."""
    import config
    
    # Test that the API token is loaded from environment
    # This will be None in test environment, which is expected
    assert hasattr(config, 'todoistApiToken')
    
    print("✓ Environment variable loading works")

def test_font_paths():
    """Test that font path configurations exist."""
    import config
    
    # Test that font path lists exist
    assert hasattr(config, 'WINDOWS_FONTS')
    assert hasattr(config, 'MACOS_FONTS')
    assert hasattr(config, 'LINUX_FONTS')
    
    # Test that they are lists
    assert isinstance(config.WINDOWS_FONTS, list)
    assert isinstance(config.MACOS_FONTS, list)
    assert isinstance(config.LINUX_FONTS, list)
    
    print("✓ Font path configurations exist")

def test_logger_configuration():
    """Test that logger is properly configured."""
    import config
    
    assert hasattr(config, 'logger')
    assert config.logger is not None
    
    print("✓ Logger is properly configured")

if __name__ == "__main__":
    # Run tests if executed directly
    test_config_import()
    test_config_values()
    test_environment_variable_loading()
    test_font_paths()
    test_logger_configuration()
    print("All basic tests passed!")
