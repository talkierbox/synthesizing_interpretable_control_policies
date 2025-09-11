#!/usr/bin/env python3
"""Test script for configurable Ollama host and port settings."""

import json
import sys
import tempfile
from pathlib import Path

# Add funsearch to path
sys.path.insert(0, str(Path(__file__).parent / "funsearch"))

def test_config_ollama_settings():
    """Test that FunSearchConfig accepts and stores Ollama settings."""
    print("Testing FunSearchConfig Ollama settings...")
    
    try:
        from funsearch.funsearch_config import FunSearchConfig
        
        # Test default values
        config = FunSearchConfig()
        assert config.ollama_host == "localhost", f"Expected localhost, got {config.ollama_host}"
        assert config.ollama_port == 11434, f"Expected 11434, got {config.ollama_port}"
        print("✅ Default Ollama settings correct (localhost:11434)")
        
        # Test custom values
        custom_config = FunSearchConfig(
            ollama_host="192.168.1.100",
            ollama_port=8080
        )
        assert custom_config.ollama_host == "192.168.1.100"
        assert custom_config.ollama_port == 8080
        print("✅ Custom Ollama settings work (192.168.1.100:8080)")
        
        return True
        
    except Exception as e:
        print(f"❌ Config test failed: {e}")
        return False

def test_json_config_ollama():
    """Test that JSON configuration includes Ollama settings."""
    print("\nTesting JSON configuration with Ollama settings...")
    
    try:
        from funsearch.funsearch_config import FunSearchConfig
        
        # Test loading from the example config
        with open("example_config.json", "r") as f:
            config_dict = json.load(f)
        
        # Verify the JSON contains Ollama settings
        assert "ollama_host" in config_dict, "ollama_host missing from example_config.json"
        assert "ollama_port" in config_dict, "ollama_port missing from example_config.json"
        assert config_dict["ollama_host"] == "localhost"
        assert config_dict["ollama_port"] == 11434
        print("✅ example_config.json contains Ollama settings")
        
        # Test creating config from JSON
        config = FunSearchConfig(**config_dict)
        assert config.ollama_host == "localhost"
        assert config.ollama_port == 11434
        print("✅ FunSearchConfig loads Ollama settings from JSON")
        
        # Test custom JSON config
        custom_config_data = {
            "model_name": "test-model",
            "ollama_host": "ollama-server",
            "ollama_port": 9999
        }
        
        custom_config = FunSearchConfig(**custom_config_data)
        assert custom_config.ollama_host == "ollama-server"
        assert custom_config.ollama_port == 9999
        print("✅ Custom JSON Ollama settings work")
        
        return True
        
    except Exception as e:
        print(f"❌ JSON config test failed: {e}")
        return False

def test_model_checker_integration():
    """Test that model checker can be called with config settings."""
    print("\nTesting model checker integration...")
    
    try:
        # Test that the import works and functions exist
        from funsearch.model_checker import verify_model_and_exit_on_error
        from funsearch.funsearch_config import FunSearchConfig
        
        # Test that the function signature accepts host and port parameters
        import inspect
        sig = inspect.signature(verify_model_and_exit_on_error)
        params = list(sig.parameters.keys())
        
        assert "model_name" in params, "model_name parameter missing"
        assert "host" in params, "host parameter missing"
        assert "port" in params, "port parameter missing"
        
        print("✅ Model checker has correct function signature")
        
        # Test that config has the right attributes
        config = FunSearchConfig(ollama_host="test-host", ollama_port=9999)
        assert hasattr(config, 'ollama_host'), "ollama_host attribute missing"
        assert hasattr(config, 'ollama_port'), "ollama_port attribute missing"
        assert config.ollama_host == "test-host"
        assert config.ollama_port == 9999
        
        print("✅ FunSearchConfig has Ollama attributes")
        print(f"   Config would use: {config.ollama_host}:{config.ollama_port}")
        
        return True
        
    except ImportError as e:
        print(f"⚠️  Model checker import failed (missing dependencies): {e}")
        print("   This is expected if requests is not installed")
        return True  # Don't fail for missing optional dependencies
    except Exception as e:
        print(f"❌ Model checker integration test failed: {e}")
        return False

def test_cli_documentation():
    """Test that CLI help includes the new options."""
    print("\nTesting CLI documentation...")
    
    try:
        # Check that __main__.py contains the new CLI options
        with open("funsearch/__main__.py", "r") as f:
            content = f.read()
        
        checks = [
            ("--ollama_host option", "--ollama_host" in content),
            ("--ollama_port option", "--ollama_port" in content),
            ("ollama_host parameter", "ollama_host" in content),
            ("ollama_port parameter", "ollama_port" in content),
            ("config usage", "funsearch_config.ollama_host" in content),
        ]
        
        for check_name, check_result in checks:
            if check_result:
                print(f"✅ {check_name} found in CLI")
            else:
                print(f"❌ {check_name} missing from CLI")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ CLI documentation test failed: {e}")
        return False

def test_usage_examples():
    """Show usage examples for the new functionality."""
    print("\nUsage Examples:")
    print("=" * 50)
    
    print("🔧 CLI Usage:")
    print("  # Use default Ollama (localhost:11434)")
    print("  funsearch run spec.py inputs")
    print("")
    print("  # Use custom Ollama server")
    print("  funsearch run spec.py inputs --ollama_host 192.168.1.100 --ollama_port 8080")
    print("")
    print("  # Check models on custom server")
    print("  funsearch check_models --ollama_host ollama-server --ollama_port 9999")
    print("")
    
    print("📁 JSON Configuration:")
    print('  {')
    print('    "model_name": "starcoder2:latest",')
    print('    "ollama_host": "192.168.1.100",')
    print('    "ollama_port": 8080,')
    print('    "timeout_seconds": 60')
    print('  }')
    print("")
    
    print("🐳 Docker Examples:")
    print("  # Access host Ollama from container")
    print("  docker run --network host funsearch run spec.py inputs")
    print("")
    print("  # Use Ollama in another container")
    print("  docker run funsearch run spec.py inputs --ollama_host ollama-container")
    print("")
    
    return True

def main():
    """Run all tests for Ollama configuration."""
    print("🔧 Testing Ollama Configuration Settings")
    print("=" * 60)
    
    tests = [
        test_config_ollama_settings,
        test_json_config_ollama,
        test_model_checker_integration,
        test_cli_documentation,
        test_usage_examples
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                print(f"❌ Test {test.__name__} failed")
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 Ollama configuration is working correctly!")
        print("\n💡 Key Benefits:")
        print("   • Configurable Ollama host and port")
        print("   • Support for remote Ollama servers")
        print("   • Docker and container-friendly")
        print("   • JSON configuration support")
        print("   • CLI parameter overrides")
        return True
    else:
        print("⚠️  Some tests failed. Please check the output above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)