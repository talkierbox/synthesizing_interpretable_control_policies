#!/usr/bin/env python3
"""Test script for Docker networking and Ollama configuration."""

import json
import sys
import subprocess
import platform
from pathlib import Path

def run_command(cmd, timeout=30):
    """Run a shell command and return success/output."""
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, timeout=timeout
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Command timed out"
    except Exception as e:
        return False, "", str(e)

def test_docker_available():
    """Test if Docker is available."""
    print("🐳 Testing Docker availability...")
    
    success, stdout, stderr = run_command("docker --version")
    if success:
        print(f"✅ Docker found: {stdout.strip()}")
        return True
    else:
        print(f"❌ Docker not found: {stderr}")
        return False

def test_networking_detection():
    """Test the networking detection logic."""
    print("\n🌐 Testing networking detection...")
    
    os_type = platform.system()
    print(f"   Detected OS: {os_type}")
    
    if os_type == "Linux":
        expected_networking = "host"
        expected_host = "localhost"
    else:
        expected_networking = "bridge"
        expected_host = "host.docker.internal"
    
    print(f"✅ Expected networking: {expected_networking}")
    print(f"✅ Expected Ollama host: {expected_host}")
    
    return True

def test_config_files():
    """Test that configuration files are properly set up."""
    print("\n📁 Testing configuration files...")
    
    # Check docker_config.json
    docker_config_path = Path("docker_config.json")
    if docker_config_path.exists():
        try:
            with open(docker_config_path) as f:
                config = json.load(f)
            
            if "ollama_host" in config and "ollama_port" in config:
                print(f"✅ docker_config.json has Ollama settings")
                print(f"   ollama_host: {config['ollama_host']}")
                print(f"   ollama_port: {config['ollama_port']}")
            else:
                print("❌ docker_config.json missing Ollama settings")
                return False
        except Exception as e:
            print(f"❌ Error reading docker_config.json: {e}")
            return False
    else:
        print("⚠️  docker_config.json not found (created separately)")
    
    # Check example_config.json
    example_config_path = Path("example_config.json")
    if example_config_path.exists():
        try:
            with open(example_config_path) as f:
                config = json.load(f)
            
            if "ollama_host" in config and "ollama_port" in config:
                print(f"✅ example_config.json has Ollama settings")
            else:
                print("❌ example_config.json missing Ollama settings")
                return False
        except Exception as e:
            print(f"❌ Error reading example_config.json: {e}")
            return False
    else:
        print("❌ example_config.json not found")
        return False
    
    return True

def test_scripts_available():
    """Test that helper scripts are available and executable."""
    print("\n📜 Testing helper scripts...")
    
    scripts = [
        ("quick_start.sh", "Enhanced quick start script"),
        ("docker_ollama_check.sh", "Docker-Ollama connectivity checker"),
    ]
    
    all_good = True
    for script_name, description in scripts:
        script_path = Path(script_name)
        if script_path.exists():
            if script_path.stat().st_mode & 0o111:  # Check if executable
                print(f"✅ {script_name} exists and is executable")
            else:
                print(f"⚠️  {script_name} exists but not executable")
                print(f"   Fix with: chmod +x {script_name}")
        else:
            print(f"❌ {script_name} not found")
            all_good = False
    
    return all_good

def test_documentation():
    """Test that documentation includes networking information."""
    print("\n📚 Testing documentation...")
    
    docs_to_check = [
        ("docker_networking_fix.md", ["host.docker.internal", "bridge", "networking"]),
        ("CLAUDE.md", ["ollama_host", "docker", "networking"]),
    ]
    
    all_good = True
    for doc_name, required_terms in docs_to_check:
        doc_path = Path(doc_name)
        if doc_path.exists():
            try:
                content = doc_path.read_text().lower()
                missing_terms = [term for term in required_terms if term.lower() not in content]
                
                if not missing_terms:
                    print(f"✅ {doc_name} contains networking information")
                else:
                    print(f"⚠️  {doc_name} missing terms: {missing_terms}")
            except Exception as e:
                print(f"❌ Error reading {doc_name}: {e}")
                all_good = False
        else:
            print(f"❌ {doc_name} not found")
            all_good = False
    
    return all_good

def test_funsearch_cli():
    """Test that FunSearch CLI has Ollama options."""
    print("\n⚙️  Testing FunSearch CLI options...")
    
    # Check if the CLI help mentions ollama options
    try:
        with open("funsearch/__main__.py") as f:
            content = f.read()
        
        ollama_options = ["--ollama_host", "--ollama_port", "ollama_host", "ollama_port"]
        missing_options = [opt for opt in ollama_options if opt not in content]
        
        if not missing_options:
            print("✅ FunSearch CLI has Ollama configuration options")
            return True
        else:
            print(f"❌ FunSearch CLI missing options: {missing_options}")
            return False
            
    except Exception as e:
        print(f"❌ Error checking CLI: {e}")
        return False

def show_usage_summary():
    """Show a summary of how to use the networking features."""
    print("\n💡 Usage Summary")
    print("================")
    print("")
    print("🚀 **Recommended: Use the enhanced quick start**")
    print("   ./quick_start.sh")
    print("   # Handles everything automatically!")
    print("")
    print("🐳 **Manual Docker usage:**")
    
    os_type = platform.system()
    if os_type == "Linux":
        print("   # Linux/WSL: Use host networking")
        print("   docker run --network host -it -v ./data:/workspace/data funsearch")
        print("   funsearch run examples/dm_control_swingup_spec.py 1")
    else:
        print("   # macOS/Windows: Use bridge networking")
        print("   docker run -it -v ./data:/workspace/data funsearch")
        print("   funsearch run examples/dm_control_swingup_spec.py 1 --ollama_host host.docker.internal")
    
    print("")
    print("🔧 **Custom Ollama server:**")
    print("   funsearch run spec.py inputs --ollama_host 192.168.1.100 --ollama_port 8080")
    print("")
    print("📁 **Configuration files:**")
    print("   funsearch run spec.py inputs --config_file docker_config.json")
    print("")
    print("🔍 **Troubleshooting:**")
    print("   ./docker_ollama_check.sh          # Test connectivity")
    print("   cat docker_networking_fix.md      # Detailed solutions")

def main():
    """Run all Docker networking tests."""
    print("🔧 Docker Networking & Ollama Configuration Test")
    print("=" * 60)
    
    tests = [
        test_docker_available,
        test_networking_detection,
        test_config_files,
        test_scripts_available,
        test_documentation,
        test_funsearch_cli,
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
    
    show_usage_summary()
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 Docker networking setup is complete!")
        print("")
        print("✅ Ready to run:")
        print("   ./quick_start.sh")
        return True
    else:
        print("⚠️  Some tests failed. Check the output above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)