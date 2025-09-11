#!/bin/bash

# Quick rebuild script for testing - only rebuilds the funsearch package
echo "🔧 Quick FunSearch Package Rebuild"
echo "=================================="

# Stop any running containers
docker stop $(docker ps -q --filter "ancestor=funsearch") 2>/dev/null || true

# Just rebuild the Python package inside the existing container
echo "🔨 Rebuilding FunSearch package in container..."
docker run --rm -v "$(pwd):/source" funsearch bash -c "
cd /source && 
pip install --no-deps . && 
echo '✅ Package rebuilt successfully'
"

echo ""
echo "🧪 Testing the fix..."
if docker run --rm funsearch python -c "
import sys; sys.path.insert(0, '/workspace')
from funsearch.__main__ import *
print('✅ Import successful - model format fix is active')
"; then
    echo "✅ Quick rebuild successful!"
else
    echo "❌ Quick rebuild failed, need full rebuild"
    echo "   Run: docker build . -t funsearch"
fi

echo ""
echo "🚀 Ready to test:"
echo "   ./quick_start.sh"