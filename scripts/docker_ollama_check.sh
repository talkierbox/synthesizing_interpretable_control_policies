#!/bin/bash
# Docker Ollama Connection Checker and Helper Script

set -e

echo "🔍 Docker Ollama Connection Checker"
echo "===================================="

# Function to test Ollama connection
test_ollama() {
    local host=$1
    local port=${2:-11434}
    echo -n "Testing $host:$port... "
    
    if timeout 5 curl -s "http://$host:$port/api/tags" >/dev/null 2>&1; then
        echo "✅ SUCCESS"
        return 0
    else
        echo "❌ FAILED"
        return 1
    fi
}

# Function to run FunSearch with detected host
run_funsearch() {
    local host=$1
    local config_file=${2:-"example_config.json"}
    
    echo ""
    echo "🚀 Running FunSearch with Ollama at $host"
    echo "Commands to use:"
    echo ""
    echo "# Using CLI parameters:"
    echo "funsearch run examples/dm_control_swingup_spec.py 1 --ollama_host $host"
    echo ""
    echo "# Using config file (create docker_config.json with ollama_host: \"$host\"):"
    echo "funsearch run examples/dm_control_swingup_spec.py 1 --config_file docker_config.json"
    echo ""
}

# Detect if we're inside Docker
if [ -f /.dockerenv ]; then
    echo "📦 Running inside Docker container"
    IN_DOCKER=true
else
    echo "🖥️  Running on host system"
    IN_DOCKER=false
fi

echo ""

if [ "$IN_DOCKER" = true ]; then
    echo "🔍 Testing Ollama connections from inside Docker..."
    echo ""
    
    # Test common Docker networking options
    HOSTS=(
        "host.docker.internal"
        "172.17.0.1"
        "gateway.docker.internal"
        "localhost"
    )
    
    FOUND_HOST=""
    
    for host in "${HOSTS[@]}"; do
        if test_ollama "$host"; then
            FOUND_HOST="$host"
            break
        fi
    done
    
    if [ -n "$FOUND_HOST" ]; then
        echo ""
        echo "🎉 Found working Ollama connection!"
        run_funsearch "$FOUND_HOST"
    else
        echo ""
        echo "❌ No Ollama connection found. Troubleshooting:"
        echo ""
        echo "1. Make sure Ollama is running on host:"
        echo "   ollama serve"
        echo ""
        echo "2. Try running Docker with host networking (Linux/WSL only):"
        echo "   docker run --network host -it -v ./data:/workspace/data funsearch"
        echo ""
        echo "3. Find your host IP and use it:"
        echo "   # Linux: ip route | grep docker0 | awk '{print \$9}'"
        echo "   # macOS: ifconfig en0 | grep 'inet ' | awk '{print \$2}'"
        echo "   docker run -it funsearch funsearch check_models --ollama_host YOUR_HOST_IP"
        echo ""
        echo "4. Check if Ollama is bound to correct interface:"
        echo "   # Should show 0.0.0.0:11434 or *:11434"
        echo "   netstat -tlnp | grep 11434"
    fi
else
    echo "🔍 Testing local Ollama connection..."
    echo ""
    
    if test_ollama "localhost"; then
        echo ""
        echo "✅ Local Ollama is running!"
        echo ""
        echo "🐳 Docker networking options:"
        echo ""
        echo "1. **Host networking (Linux/WSL only):**"
        echo "   docker run --network host -it -v ./data:/workspace/data funsearch"
        echo ""
        echo "2. **Bridge networking (cross-platform):**"
        echo "   docker run -it -v ./data:/workspace/data funsearch"
        echo "   # Then inside container:"
        echo "   funsearch run examples/dm_control_swingup_spec.py 1 --ollama_host host.docker.internal"
        echo ""
        echo "3. **Using config file:**"
        echo "   # Use docker_config.json with ollama_host: \"host.docker.internal\""
        echo "   docker run -it -v ./data:/workspace/data funsearch"
        echo "   funsearch run examples/dm_control_swingup_spec.py 1 --config_file docker_config.json"
    else
        echo ""
        echo "❌ Ollama not running locally. Start it with:"
        echo "   ollama serve"
    fi
fi

echo ""
echo "💡 For more detailed networking solutions, see:"
echo "   cat docker_networking_fix.md"