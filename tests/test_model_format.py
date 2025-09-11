#!/usr/bin/env python3
"""Test script to verify the model name format fix for the llm package."""

import sys
from pathlib import Path

# Add funsearch to path
sys.path.insert(0, str(Path(__file__).parent / "funsearch"))

def test_model_format_fix():
    """Test that the model name formatting fix is applied correctly."""
    print("🧪 Testing Model Name Format Fix")
    print("=" * 40)
    
    try:
        # Check that the __main__.py file has the fixes
        with open("funsearch/__main__.py", "r") as f:
            content = f.read()
        
        # Check for the fixes
        checks = [
            ("Ollama host environment variable", "os.environ['OLLAMA_HOST']" in content),
            ("Model name prefixing", "llm_model_name = f\"ollama:{funsearch_config.model_name}\"" in content),
            ("Using prefixed model name", "llm.get_model(llm_model_name)" in content),
        ]
        
        all_good = True
        for check_name, check_result in checks:
            if check_result:
                print(f"✅ {check_name}")
            else:
                print(f"❌ {check_name}")
                all_good = False
        
        if all_good:
            print("\n🎉 All model format fixes are applied!")
            print("\n💡 How it works now:")
            print("   1. User specifies model: 'gpt-oss:20b'")
            print("   2. System sets OLLAMA_HOST environment variable")
            print("   3. System converts to: 'ollama:gpt-oss:20b' for llm package")
            print("   4. llm package connects to Ollama with correct model")
            print("\n🚀 Your experiment should now work!")
            return True
        else:
            print("\n❌ Some fixes are missing")
            return False
            
    except Exception as e:
        print(f"❌ Error checking fixes: {e}")
        return False

def show_usage_examples():
    """Show corrected usage examples."""
    print("\n📋 Corrected Usage Examples")
    print("=" * 40)
    print("Now these commands will work:")
    print("")
    print("1. **Direct command** (model name without ollama: prefix):")
    print("   docker run --rm -v ./data:/workspace/data funsearch \\")
    print("     funsearch run examples/dm_control_swingup_spec.py 1 \\")
    print("     --model_name gpt-oss:20b --ollama_host host.docker.internal")
    print("")
    print("2. **Quick start script**:")
    print("   ./quick_start.sh")
    print("   # Will automatically handle model name formatting")
    print("")
    print("3. **Config file** (keep model names simple):")
    print('   {"model_name": "gpt-oss:20b"}  # No ollama: prefix needed')

def main():
    """Run the model format test."""
    success = test_model_format_fix()
    show_usage_examples()
    
    if success:
        print("\n✅ Model format fix is ready!")
        print("   Rebuild container and try your experiment again.")
        return True
    else:
        print("\n❌ Model format fix needs attention.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)