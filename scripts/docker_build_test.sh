#!/bin/bash

# Quick Docker build test script for the refactored FunSearch system

echo "🐳 Testing Docker build for refactored FunSearch system..."
echo "============================================================"

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker and try again."
    exit 1
fi

echo "✅ Docker is running"

# Build the image
echo "🔨 Building Docker image..."
if docker build . -t funsearch-test; then
    echo "✅ Docker build successful"
else
    echo "❌ Docker build failed"
    exit 1
fi

# Test the image
echo "🧪 Testing the built image..."
if docker run --rm funsearch-test funsearch --help; then
    echo "✅ FunSearch CLI is working"
else
    echo "❌ FunSearch CLI test failed"
    exit 1
fi

# Test auto-configuration
echo "🔍 Testing auto-configuration..."
if docker run --rm funsearch-test python -c "
from funsearch.funsearch_config import FunSearchConfig
with open('examples/dm_control_swingup_spec.py', 'r') as f:
    spec = f.read()
config = FunSearchConfig.from_spec_file(spec)
print('✅ Auto-configuration working:', config.method_str)
"; then
    echo "✅ Auto-configuration test passed"
else
    echo "❌ Auto-configuration test failed"
    exit 1
fi

echo ""
echo "🎉 All Docker tests passed!"
echo ""
echo "📝 Usage examples:"
echo "# Run basic experiment:"
echo "docker run --network host -it -v ./data:/workspace/data funsearch-test"
echo "funsearch run examples/dm_control_swingup_spec.py 1 --enable_plots"
echo ""
echo "# Run with custom config:"
echo "funsearch run examples/dm_control_swingup_spec.py 1 --config_file example_config.json --enable_plots"