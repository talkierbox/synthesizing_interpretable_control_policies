# Docker Networking Solutions for Ollama Access

## Problem
The containerized FunSearch can't communicate with Ollama running on the host machine due to Docker network isolation.

## Solutions

### 1. **Host Networking (Recommended - Linux/WSL)**
```bash
# Use host networking (shares host's network stack)
docker run --network host -it -v ./data:/workspace/data funsearch
funsearch run examples/dm_control_swingup_spec.py 1
```

**Pros:** Simple, direct access to host services
**Cons:** Only works on Linux/WSL, not macOS

### 2. **Host Gateway (Cross-platform)**
```bash
# Use Docker's host.docker.internal (macOS/Windows)
docker run -it -v ./data:/workspace/data funsearch
funsearch run examples/dm_control_swingup_spec.py 1 --ollama_host host.docker.internal

# Or use host IP directly
docker run -it -v ./data:/workspace/data funsearch  
funsearch run examples/dm_control_swingup_spec.py 1 --ollama_host 192.168.1.XXX
```

### 3. **Bridge Network with Host IP**
```bash
# Find your host IP
ip route | grep docker0 | awk '{print $9}'  # Linux
# Or use: docker run --rm alpine ip route | grep default | awk '{print $3}'

# Run container with host IP
docker run -it -v ./data:/workspace/data funsearch
funsearch run examples/dm_control_swingup_spec.py 1 --ollama_host 172.17.0.1
```

### 4. **Custom Bridge Network**
```bash
# Create custom network
docker network create funsearch-net

# Run Ollama in container
docker run -d --name ollama-server --network funsearch-net ollama/ollama

# Run FunSearch with same network
docker run --network funsearch-net -it -v ./data:/workspace/data funsearch
funsearch run examples/dm_control_swingup_spec.py 1 --ollama_host ollama-server
```

## Platform-Specific Instructions

### **Linux/WSL2**
```bash
# Best option: Use host networking
docker run --network host -it -v ./data:/workspace/data funsearch
```

### **macOS**
```bash
# Option 1: Use host.docker.internal
docker run -it -v ./data:/workspace/data funsearch
funsearch run examples/dm_control_swingup_spec.py 1 --ollama_host host.docker.internal

# Option 2: Use host IP (find with: ifconfig en0 | grep inet)
docker run -it -v ./data:/workspace/data funsearch
funsearch run examples/dm_control_swingup_spec.py 1 --ollama_host 192.168.1.XXX
```

### **Windows**
```bash
# Use host.docker.internal
docker run -it -v ./data:/workspace/data funsearch
funsearch run examples/dm_control_swingup_spec.py 1 --ollama_host host.docker.internal
```

## Verification Commands

### Check Ollama accessibility from container:
```bash
# Test connection from inside container
docker run --rm curlimages/curl curl -s http://host.docker.internal:11434/api/tags
docker run --rm curlimages/curl curl -s http://172.17.0.1:11434/api/tags

# Test with FunSearch model checker
docker run -it funsearch funsearch check_models --ollama_host host.docker.internal
```

### Check your host IP:
```bash
# Linux
hostname -I | awk '{print $1}'
ip route get 1.1.1.1 | awk '{print $7}'

# macOS
ifconfig en0 | grep "inet " | awk '{print $2}'

# Windows (PowerShell)
(Get-NetIPAddress -AddressFamily IPv4 -InterfaceAlias "Ethernet").IPAddress
```