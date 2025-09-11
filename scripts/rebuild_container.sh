#!/bin/bash

# Quick container rebuild script
# Use this to rebuild the Docker container with latest changes

echo "🔧 FunSearch Container Rebuild"
echo "=============================="

# Stop any running containers
echo "🛑 Stopping any running FunSearch containers..."
docker stop $(docker ps -q --filter "ancestor=funsearch") 2>/dev/null || true

# Remove stopped containers
echo "🗑️  Removing stopped FunSearch containers..."
docker rm $(docker ps -aq --filter "ancestor=funsearch") 2>/dev/null || true

# Remove existing image
echo "🗑️  Removing existing FunSearch image..."
docker rmi funsearch 2>/dev/null || true

# Build fresh image
echo "🔨 Building fresh FunSearch image..."
if docker build . -t funsearch; then
    echo "✅ Container rebuilt successfully!"
else
    echo "❌ Failed to build container"
    exit 1
fi

# Test the new CLI options
echo ""
echo "🧪 Testing new CLI options..."
if docker run --rm funsearch funsearch run --help | grep -q "ollama_host"; then
    echo "✅ New ollama_host option available"
else
    echo "❌ ollama_host option not found"
    exit 1
fi

if docker run --rm funsearch funsearch run --help | grep -q "ollama_port"; then
    echo "✅ New ollama_port option available"
else
    echo "❌ ollama_port option not found"
    exit 1
fi

echo ""
echo "🎉 Container rebuild complete!"
echo ""
echo "📋 Available options:"
docker run --rm funsearch funsearch run --help | grep -E "(ollama_host|ollama_port|enable_plots)"

echo ""
echo "🚀 Now you can run:"
echo "   ./quick_start.sh                    # Use the guided setup"
echo "   docker run --rm -it funsearch      # Manual container access"