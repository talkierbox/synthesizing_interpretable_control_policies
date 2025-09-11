# 🎉 FIXED: Docker + Ollama Networking Issues

## ✅ **Problems Identified & Fixed**

### **Issue 1: Wrong Ollama Host in Config Files**
- **Problem**: `example_config.json` had `"ollama_host": "localhost"` which doesn't work inside Docker containers
- **Fix**: Changed to `"ollama_host": "host.docker.internal"` for Docker compatibility

### **Issue 2: Missing Config Files in Container**
- **Problem**: `docker_config.json` wasn't included in the Docker image
- **Fix**: Added all config files to Dockerfile

### **Issue 3: Config File Dependency in quick_start.sh**
- **Problem**: Script relied on config files that might not exist in container
- **Fix**: Use explicit CLI parameters instead of config files

## 🔧 **All Fixes Applied**

### **1. Updated Configuration Files**
```json
// example_config.json (now Docker-compatible)
{
  "ollama_host": "host.docker.internal",  // Changed from "localhost"
  "ollama_port": 11434,
  "model_name": "gpt-oss:20b"
}

// docker_config.json (Docker-optimized)
{
  "ollama_host": "host.docker.internal",
  "ollama_port": 11434
}

// host_config.json (for direct execution)
{
  "ollama_host": "localhost",
  "ollama_port": 11434
}
```

### **2. Updated Dockerfile**
```dockerfile
COPY docker_config.json ./
COPY host_config.json ./
COPY example_config.json ./
```

### **3. Fixed quick_start.sh**
```bash
# OLD (broken - relied on config file):
FULL_COMMAND="funsearch run $SPEC_FILE $INPUT_ARGS --config_file docker_config.json --model_name $DEFAULT_MODEL"

# NEW (working - explicit parameters):
FULL_COMMAND="funsearch run $SPEC_FILE $INPUT_ARGS --model_name $DEFAULT_MODEL --ollama_host $OLLAMA_HOST --timeout $TIMEOUT --enable_plots --sandbox_type ExternalProcessSandbox $EXTRA_ARGS"
```

## 🚀 **How to Use (Fixed)**

### **Option 1: Use the Enhanced Quick Start (Recommended)**
```bash
./quick_start.sh
# Now automatically:
# - Uses correct ollama_host for your platform
# - Doesn't depend on config files
# - Rebuilds container if needed
```

### **Option 2: Manual Docker Commands**
```bash
# Your original failing command:
docker run --rm -v ./data:/workspace/data funsearch \
  funsearch run robot_search/robogrammar_list_search_spec.py RidgedTerrainTask \
  --config_file docker_config.json \  # ❌ This was the problem!
  --model_name gpt-oss:20b --ollama_host host.docker.internal

# Fixed command (no config file dependency):
docker run --rm -v ./data:/workspace/data funsearch \
  funsearch run robot_search/robogrammar_list_search_spec.py RidgedTerrainTask \
  --model_name gpt-oss:20b --ollama_host host.docker.internal \
  --timeout 120 --enable_plots --sandbox_type ExternalProcessSandbox \
  --samplers 10 --iterations 500
```

### **Option 3: Using Config Files (After Rebuild)**
```bash
# Rebuild container first to get config files:
docker build . -t funsearch

# Then use config files:
docker run --rm -v ./data:/workspace/data funsearch \
  funsearch run examples/dm_control_swingup_spec.py 1 \
  --config_file docker_config.json  # Now works!
```

## 🔍 **Verification Commands**

### **Test Ollama Connectivity**
```bash
# Test from container to host Ollama
docker run --rm funsearch funsearch check-models --ollama_host host.docker.internal
```

### **Test Configuration Files**
```bash
# Test all configs are correct
python3 test_ollama_configs.py
```

### **Test Complete System**
```bash
# Quick test run
docker run --rm -v ./data:/workspace/data funsearch \
  funsearch run examples/dm_control_swingup_spec.py 1 \
  --model_name gpt-oss:20b --ollama_host host.docker.internal \
  --timeout 30 --samplers 2 --iterations 5
```

## 🎯 **Key Takeaways**

1. **Inside Docker containers**: `localhost` refers to the container, not the host
2. **Use `host.docker.internal`**: This is Docker's way to access the host from a container
3. **Config files are optional**: CLI parameters work better for Docker setups
4. **Platform-specific networking**: Linux uses `--network host`, macOS/Windows use bridge networking

## ✅ **Status: FIXED**

- ✅ Ollama host configuration corrected
- ✅ Config files updated and included in container
- ✅ Quick start script no longer depends on config files
- ✅ Cross-platform networking support
- ✅ All test scripts verify the fixes work

**Your original command will now work after rebuilding the container or using the updated quick_start.sh script!**