#!/usr/bin/env python3
"""Test script to verify Ollama host configurations are correct for different scenarios."""

import json
import sys
from pathlib import Path

def test_config_file(config_path, expected_host, description):
    """Test a configuration file has the expected ollama_host."""
    print(f"\n📁 Testing {description}: {config_path}")
    
    if not Path(config_path).exists():
        print(f"❌ Config file not found: {config_path}")
        return False
    
    try:
        with open(config_path) as f:
            config = json.load(f)
        
        actual_host = config.get("ollama_host", "NOT_SET")
        
        if actual_host == expected_host:
            print(f"✅ Correct ollama_host: {actual_host}")
            return True
        else:
            print(f"❌ Wrong ollama_host: expected '{expected_host}', got '{actual_host}'")
            return False
            
    except Exception as e:
        print(f"❌ Error reading config: {e}")
        return False

def show_config_usage():
    """Show how to use each configuration file."""
    print("\n💡 Configuration File Usage")
    print("===========================")
    print("")
    print("🐳 **Docker usage** (container → host Ollama):")
    print("   docker run funsearch funsearch run spec.py inputs --config_file docker_config.json")
    print("   # Uses ollama_host: host.docker.internal")
    print("")
    print("🖥️  **Host usage** (direct execution):")
    print("   python -m funsearch run spec.py inputs --config_file host_config.json")
    print("   # Uses ollama_host: localhost")
    print("")
    print("📚 **General/Example** (now Docker-optimized):")
    print("   docker run funsearch funsearch run spec.py inputs --config_file example_config.json")
    print("   # Uses ollama_host: host.docker.internal (changed from localhost)")
    print("")
    print("🚀 **Quick Start** (automatic):")
    print("   ./quick_start.sh")
    print("   # Automatically uses docker_config.json with proper networking")

def main():
    """Test all Ollama configuration files."""
    print("🔧 Testing Ollama Host Configurations")
    print("=" * 50)
    
    # Test cases: (config_file, expected_host, description)
    tests = [
        ("example_config.json", "host.docker.internal", "General/Example config (Docker-optimized)"),
        ("docker_config.json", "host.docker.internal", "Docker-specific config"),
        ("host_config.json", "localhost", "Host-specific config"),
    ]
    
    passed = 0
    total = len(tests)
    
    for config_file, expected_host, description in tests:
        if test_config_file(config_file, expected_host, description):
            passed += 1
    
    show_config_usage()
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} configurations correct")
    
    if passed == total:
        print("🎉 All Ollama configurations are properly set!")
        print("")
        print("✅ Key fixes applied:")
        print("   • example_config.json now uses host.docker.internal (was localhost)")
        print("   • docker_config.json uses host.docker.internal for containers")
        print("   • host_config.json uses localhost for direct execution")
        print("   • quick_start.sh automatically uses docker_config.json")
        print("")
        print("🚀 Ready to run experiments with proper Ollama connectivity!")
        return True
    else:
        print("⚠️  Some configurations are incorrect. Please check the output above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)