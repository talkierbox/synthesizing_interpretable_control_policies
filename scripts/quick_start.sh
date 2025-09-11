#!/bin/bash

# Enhanced Quick Start Script for FunSearch with Docker and Ollama Setup
# Automatically handles Docker containers, Ollama setup, and networking

set -e

echo "🚀 FunSearch Complete Setup - Docker + Ollama Quick Start"
echo "=========================================================="

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check if Ollama is running
check_ollama_running() {
    curl -s http://localhost:11434/api/tags >/dev/null 2>&1
}

# Function to wait for Ollama to be ready
wait_for_ollama() {
    local max_attempts=30
    local attempt=1
    
    echo "⏳ Waiting for Ollama to be ready..."
    while [ $attempt -le $max_attempts ]; do
        if check_ollama_running; then
            echo "✅ Ollama is running!"
            return 0
        fi
        
        echo "   Attempt $attempt/$max_attempts..."
        sleep 2
        attempt=$((attempt + 1))
    done
    
    echo "❌ Ollama failed to start after ${max_attempts} attempts"
    return 1
}

# Function to get the best networking option for Docker
detect_docker_networking() {
    local os_type=$(uname -s)
    
    case "$os_type" in
        "Linux")
            echo "host"  # Use host networking on Linux
            ;;
        "Darwin")
            echo "bridge"  # Use bridge with host.docker.internal on macOS
            ;;
        *)
            echo "bridge"  # Default to bridge networking
            ;;
    esac
}

# Function to get the appropriate Ollama host for Docker
get_ollama_host_for_docker() {
    local networking=$1
    
    if [ "$networking" = "host" ]; then
        echo "localhost"
    else
        echo "host.docker.internal"
    fi
}

echo ""
echo "🔧 System Requirements Check"
echo "============================"

# Check Docker
if ! command_exists docker; then
    echo "❌ Docker not found. Please install Docker first:"
    echo "   macOS: https://docs.docker.com/desktop/mac/"
    echo "   Linux: https://docs.docker.com/engine/install/"
    echo "   Windows: https://docs.docker.com/desktop/windows/"
    exit 1
fi
echo "✅ Docker found"

# Check Ollama
if ! command_exists ollama; then
    echo "❌ Ollama not found. Installing Ollama..."
    if command_exists curl; then
        curl -fsSL https://ollama.ai/install.sh | sh
        echo "✅ Ollama installed"
    else
        echo "❌ Please install Ollama manually: https://ollama.ai/"
        exit 1
    fi
else
    echo "✅ Ollama found"
fi

echo ""
echo "🛑 Cleanup: Stopping any existing containers"
echo "============================================="

# Stop any running FunSearch containers
if docker ps --format "table {{.Names}}" | grep -q funsearch; then
    echo "🛑 Stopping existing FunSearch containers..."
    docker stop $(docker ps -q --filter "ancestor=funsearch") 2>/dev/null || true
fi

# Remove any stopped FunSearch containers
if docker ps -a --format "table {{.Names}}" | grep -q funsearch; then
    echo "🗑️  Removing stopped FunSearch containers..."
    docker rm $(docker ps -aq --filter "ancestor=funsearch") 2>/dev/null || true
fi

echo "✅ Container cleanup complete"

echo ""
echo "🔧 Ollama Setup"
echo "==============="

# Check if Ollama is running
if check_ollama_running; then
    echo "✅ Ollama is already running"
else
    echo "🚀 Starting Ollama service..."
    
    # Start Ollama in background
    if command_exists systemctl && systemctl is-active --quiet ollama 2>/dev/null; then
        echo "   Using systemd service..."
        sudo systemctl start ollama
    else
        echo "   Starting Ollama server in background..."
        ollama serve > /tmp/ollama.log 2>&1 &
        OLLAMA_PID=$!
        echo "   Ollama PID: $OLLAMA_PID"
    fi
    
    # Wait for Ollama to be ready
    if ! wait_for_ollama; then
        echo "❌ Failed to start Ollama. Check logs:"
        echo "   tail /tmp/ollama.log"
        exit 1
    fi
fi

# Check/pull required model
echo ""
echo "📦 Model Management"
echo "=================="

DEFAULT_MODEL="gpt-oss:20b"
echo "🔍 Checking for model: $DEFAULT_MODEL"

if ollama list | grep -q "$DEFAULT_MODEL"; then
    echo "✅ Model $DEFAULT_MODEL is available"
else
    echo "📥 Pulling model $DEFAULT_MODEL (this may take a while)..."
    if ollama pull "$DEFAULT_MODEL"; then
        echo "✅ Model pulled successfully"
    else
        echo "⚠️  Failed to pull $DEFAULT_MODEL, falling back to alternatives..."
        
        # Try alternative models
        for alt_model in "starcoder2:latest" "deepseek-coder:latest" "starcoder:latest"; do
            echo "📥 Trying $alt_model..."
            if ollama pull "$alt_model"; then
                DEFAULT_MODEL="$alt_model"
                echo "✅ Using $alt_model instead"
                break
            fi
        done
    fi
fi

echo ""
echo "🐳 Docker Setup"
echo "==============="

# Create data directory
echo "📁 Setting up data directory..."
mkdir -p data
chmod 755 data
echo "✅ Data directory ready: $(pwd)/data"

# Force rebuild of the FunSearch image to ensure latest changes
echo "🔨 Rebuilding FunSearch image to ensure latest updates..."

# Remove existing image to force rebuild
if docker image inspect funsearch &> /dev/null; then
    echo "🗑️  Removing existing FunSearch image..."
    docker rmi funsearch 2>/dev/null || true
fi

# Build fresh image
echo "⚙️  Building fresh FunSearch image..."
if docker build . -t funsearch; then
    echo "✅ Fresh image built successfully"
else
    echo "❌ Failed to build image"
    exit 1
fi

# Detect best networking approach
NETWORKING=$(detect_docker_networking)
OLLAMA_HOST=$(get_ollama_host_for_docker "$NETWORKING")

echo "🌐 Detected networking: $NETWORKING"
echo "🎯 Ollama host for Docker: $OLLAMA_HOST"

# Test Docker networking
echo ""
echo "🔍 Testing Docker connectivity..."
if [ "$NETWORKING" = "host" ]; then
    NETWORK_ARGS="--network host"
    OLLAMA_TEST_CMD="curl -s http://localhost:11434/api/tags"
    HOST_TEST_CMD="curl -s --connect-timeout 2 http://localhost:5555 || echo 'connection-test'"
    echo "🌐 Using host networking - container can access all host ports directly"
else
    NETWORK_ARGS=""
    OLLAMA_TEST_CMD="curl -s http://host.docker.internal:11434/api/tags"
    HOST_TEST_CMD="curl -s --connect-timeout 2 http://host.docker.internal:5555 || echo 'connection-test'"
    echo "🌐 Using bridge networking with host.docker.internal"
fi

# Test Ollama connectivity
if docker run --rm $NETWORK_ARGS curlimages/curl $OLLAMA_TEST_CMD >/dev/null 2>&1; then
    echo "✅ Docker can reach Ollama (port 11434)!"
else
    echo "⚠️  Docker-Ollama connectivity test failed, but proceeding anyway..."
fi

# Test host port 5555 connectivity
if docker run --rm $NETWORK_ARGS curlimages/curl $HOST_TEST_CMD >/dev/null 2>&1; then
    echo "✅ Docker can reach host port 5555!"
else
    echo "⚠️  Host port 5555 not responding (this is normal if nothing is running there)"
fi

echo ""
echo "🎯 Experiment Selection"
echo "======================="

# Experiment options
echo "Choose your experiment:"
echo ""
echo "🎮 CONTROL POLICY SYNTHESIS:"
echo "  1) Pendulum Swing-Up     - Learn to balance an inverted pendulum"
echo "  2) Ball-in-Cup          - Learn to catch a ball with a cup"
echo ""
echo "🤖 ROBOT MORPHOLOGY DESIGN:"  
echo "  3) Robot Grammar (Prog) - Evolve robot designs using rule sequences"
echo "  4) Robot Grammar (List) - Generate complete robot designs as lists"
echo ""
echo "⚙️  QUICK OPTIONS:"
echo "  5) Demo run (fast)      - Quick 5-minute demo with pendulum"
echo "  6) Custom experiment    - Enter your own parameters"
echo ""

# Get user choice
while true; do
    read -p "Choose experiment (1-6): " choice
    case $choice in
        1|2|3|4|5|6) break;;
        *) echo "❌ Please enter 1, 2, 3, 4, 5, or 6";;
    esac
done

# Set experiment parameters
case $choice in
    1)
        SPEC_FILE="examples/dm_control_swingup_spec.py"
        INPUT_ARGS="1"
        DESCRIPTION="Pendulum Swing-Up"
        TIMEOUT="60"
        EXTRA_ARGS="--samplers 20 --iterations 1000"
        ;;
    2)
        SPEC_FILE="examples/dm_control_ballcup_spec.py" 
        INPUT_ARGS="1"
        DESCRIPTION="Ball-in-Cup"
        TIMEOUT="90"
        EXTRA_ARGS="--samplers 15 --iterations 800"
        ;;
    3)
        SPEC_FILE="robot_search/robogrammar_program_search_spec.py"
        INPUT_ARGS="RidgedTerrainTask"
        DESCRIPTION="Robot Grammar (Program-based)"
        TIMEOUT="120"
        EXTRA_ARGS="--samplers 10 --iterations 500"
        ;;
    4)
        SPEC_FILE="robot_search/robogrammar_list_search_spec.py"
        INPUT_ARGS="RidgedTerrainTask"
        DESCRIPTION="Robot Grammar (List-based)"
        TIMEOUT="120"
        EXTRA_ARGS="--samplers 10 --iterations 500"
        ;;
    5)
        SPEC_FILE="examples/dm_control_swingup_spec.py"
        INPUT_ARGS="1"
        DESCRIPTION="Quick Demo (5 minutes)"
        TIMEOUT="30"
        EXTRA_ARGS="--samplers 5 --iterations 50"
        ;;
    6)
        echo ""
        echo "🔧 Custom Experiment Setup:"
        echo "Available spec files:"
        echo "  - examples/dm_control_swingup_spec.py"
        echo "  - examples/dm_control_ballcup_spec.py"
        echo "  - robot_search/robogrammar_program_search_spec.py"
        echo "  - robot_search/robogrammar_list_search_spec.py"
        echo ""
        read -p "Enter spec file path: " SPEC_FILE
        read -p "Enter input arguments: " INPUT_ARGS
        read -p "Enter timeout (seconds): " TIMEOUT
        read -p "Extra args (--samplers 10 --iterations 100): " EXTRA_ARGS
        DESCRIPTION="Custom Experiment"
        ;;
esac

# Show experiment summary
echo ""
echo "🎯 Experiment Configuration"
echo "==========================="
echo "  Description: $DESCRIPTION"
echo "  Spec file:   $SPEC_FILE"
echo "  Input args:  $INPUT_ARGS"
echo "  Timeout:     ${TIMEOUT}s"
echo "  Model:       $DEFAULT_MODEL"
echo "  Ollama host: $OLLAMA_HOST (Docker-optimized)"
echo "  Networking:  $NETWORKING"
echo "  Extra args:  $EXTRA_ARGS"
echo "  Output:      $(pwd)/data/"
echo ""

# Confirm before running
while true; do
    read -p "🚀 Start experiment? (y/n): " run_choice
    case $run_choice in
        [Yy]*) break;;
        [Nn]*) 
            echo "❌ Experiment cancelled"
            exit 0;;
        *) echo "❌ Please answer y or n";;
    esac
done

# Construct and run the command
echo ""
echo "🏃 Starting Experiment: $DESCRIPTION"
echo "====================================="
echo "   This may take several minutes to hours depending on the experiment..."
echo "   Logs will be saved to: $(pwd)/data/"
echo "   Press Ctrl+C to stop the experiment"
echo ""

# Build the command with explicit parameters (no config file dependency)
FULL_COMMAND="funsearch run $SPEC_FILE $INPUT_ARGS --model_name $DEFAULT_MODEL --ollama_host $OLLAMA_HOST --timeout $TIMEOUT --enable_plots --sandbox_type ExternalProcessSandbox $EXTRA_ARGS"

echo "📋 Docker command:"
echo "   docker run $NETWORK_ARGS --rm -v $(pwd)/data:/workspace/data funsearch $FULL_COMMAND"
echo ""

# Run the experiment
echo "🚀 Starting container..."
if docker run $NETWORK_ARGS --rm -v "$(pwd)/data:/workspace/data" funsearch $FULL_COMMAND; then
    echo ""
    echo "🎉 Experiment completed successfully!"
    echo ""
    echo "📊 Check your results:"
    echo "   ls -la data/"
    echo "   ls -la data/*/plots/"
    echo ""
    echo "📈 View metrics:"
    echo "   cat data/*/experiment_metrics.json"
    echo "   open data/*/plots/  # View generated plots"
    echo ""
    echo "🚀 Quick restart:"
    echo "   ./quick_start.sh                    # Run this script again"
    echo ""
    echo "🐳 Manual Docker access:"
    echo "   docker run $NETWORK_ARGS -it -v $(pwd)/data:/workspace/data funsearch"
    echo ""
else
    echo ""
    echo "❌ Experiment failed!"
    echo ""
    echo "📋 Debugging steps:"
    echo "   1. Check Ollama is running: curl http://localhost:11434/api/tags"
    echo "   2. Check model is available: ollama list"
    echo "   3. Check logs: ls -la data/ && cat data/*/metrics.log"
    echo "   4. Test networking: ./docker_ollama_check.sh"
    echo ""
    echo "🔧 Manual troubleshooting:"
    echo "   docker run $NETWORK_ARGS -it -v $(pwd)/data:/workspace/data funsearch bash"
    echo "   # Then inside container: funsearch check_models --ollama_host $OLLAMA_HOST"
    echo ""
fi

echo "📚 For more information, see:"
echo "   docker_networking_fix.md  # Networking solutions"
echo "   USAGE_GUIDE.txt          # Advanced usage"