#!/bin/bash

# Test script to verify the Docker command works without config file dependency

echo "🧪 Testing Docker FunSearch Command"
echo "==================================="

# The command that should work (from your error message)
echo "Testing the exact command that failed..."
echo ""

# Simulate the fixed command without config file dependency
SPEC_FILE="robot_search/robogrammar_list_search_spec.py"
INPUT_ARGS="RidgedTerrainTask"
DEFAULT_MODEL="gpt-oss:20b"
OLLAMA_HOST="host.docker.internal"
TIMEOUT="120"
EXTRA_ARGS="--samplers 10 --iterations 500"

# Fixed command (no config file)
FIXED_COMMAND="funsearch run $SPEC_FILE $INPUT_ARGS --model_name $DEFAULT_MODEL --ollama_host $OLLAMA_HOST --timeout $TIMEOUT --enable_plots --sandbox_type ExternalProcessSandbox $EXTRA_ARGS"

echo "🔧 Original failing command:"
echo "   funsearch run robot_search/robogrammar_list_search_spec.py RidgedTerrainTask --config_file docker_config.json --model_name gpt-oss:20b --ollama_host host.docker.internal --enable_plots --samplers 10 --iterations 500"
echo ""
echo "✅ Fixed command (no config file dependency):"
echo "   $FIXED_COMMAND"
echo ""

# Test if we can at least get the help to show the command would be valid
echo "🧪 Testing command syntax with --help..."
if docker run --rm funsearch funsearch run --help | grep -q "ollama_host"; then
    echo "✅ Container has ollama_host option"
else
    echo "❌ Container missing ollama_host option - needs rebuild"
fi

echo ""
echo "📋 What to do:"
echo "1. Rebuild container: docker build . -t funsearch"
echo "2. Or run: ./rebuild_container.sh"
echo "3. Then run: ./quick_start.sh (it will use the fixed command)"
echo ""
echo "The main fixes:"
echo "✅ Removed config file dependency from quick_start.sh"
echo "✅ Added docker_config.json to Dockerfile"
echo "✅ Use explicit CLI parameters instead of config files"