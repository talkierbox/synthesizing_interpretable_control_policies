# FunSearch Configuration Tuning Guide

This guide helps you optimize FunSearch settings for different scenarios and hardware configurations.

## 🎯 Quick Configuration Recipes

### 🏃 **Fast Development/Testing**
```json
{
  "model_name": "starcoder-7b:latest",
  "samples_per_prompt": 2,
  "timeout_seconds": 20,
  "max_iterations": 100,
  "num_samplers": 5,
  "sandbox_type": "ExternalProcessSandbox"
}
```
*Use for: Quick experiments, debugging, proof-of-concepts*

### ⚡ **High-Performance Exploration**
```json
{
  "model_name": "starcoder-7b:latest", 
  "samples_per_prompt": 4,
  "timeout_seconds": 60,
  "max_iterations": 1000,
  "num_samplers": 25,
  "sandbox_type": "ExternalProcessSandbox"
}
```
*Use for: Serious research, finding optimal solutions*

### 🤖 **Robot Morphology Design**
```json
{
  "model_name": "starcoder-7b:latest",
  "samples_per_prompt": 3,
  "timeout_seconds": 120,
  "max_iterations": 500,
  "num_samplers": 20,
  "sandbox_type": "ExternalProcessSandbox"
}
```
*Use for: Robot design tasks (longer physics simulations)*

### 💻 **Limited Hardware**
```json
{
  "model_name": "starcoder-7b:latest",
  "samples_per_prompt": 2,
  "timeout_seconds": 30,
  "max_iterations": 200,
  "num_samplers": 8,
  "sandbox_type": "ExternalProcessSandbox"
}
```
*Use for: Laptops, limited CPU/memory*

## 🔧 Parameter Tuning Guide

### 📈 **Performance vs Quality Tradeoffs**

| Setting | Fast (Lower Quality) | Balanced | Slow (Higher Quality) |
|---------|---------------------|----------|----------------------|
| `model_name` | starcoder-7b | starcoder-7b | starcoder2-15b |
| `samples_per_prompt` | 1-2 | 2-4 | 4-8 |
| `timeout_seconds` | 15-30 | 30-60 | 60-180 |
| `num_samplers` | 5-10 | 15-25 | 25-50 |
| `max_iterations` | 50-200 | 500-1000 | 1000+ |

### 🎮 **Problem-Specific Settings**

#### **Simple Control (Pendulum, CartPole)**
- `timeout_seconds`: 20-40
- `max_iterations`: 200-500
- `samples_per_prompt`: 2-3

#### **Complex Control (Humanoid, Manipulation)**  
- `timeout_seconds`: 60-120
- `max_iterations`: 500-1500
- `samples_per_prompt`: 3-4

#### **Robot Morphology Design**
- `timeout_seconds`: 90-180 (physics simulation overhead)
- `max_iterations`: 300-800  
- `samples_per_prompt`: 3-5

### 💾 **Hardware Optimization**

#### **High-End Desktop (32GB RAM, RTX 4090)**
```json
{
  "model_name": "starcoder2-15b:latest",
  "samples_per_prompt": 6,
  "num_samplers": 40,
  "timeout_seconds": 90
}
```

#### **Mid-Range Desktop (16GB RAM, RTX 3080)**
```json
{
  "model_name": "starcoder-7b:latest", 
  "samples_per_prompt": 4,
  "num_samplers": 20,
  "timeout_seconds": 60
}
```

#### **Laptop (8GB RAM, Integrated GPU)**
```json
{
  "model_name": "starcoder-7b:latest",
  "samples_per_prompt": 2,
  "num_samplers": 8,
  "timeout_seconds": 30
}
```

## 🔍 **Monitoring and Optimization**

### 📊 **Key Metrics to Watch**

1. **Program Success Rate**: Target >10% programs executing successfully
2. **LLM Response Time**: Should be <5s per response for 7B models
3. **Score Improvement**: Look for steady improvement in first 100-300 iterations
4. **Resource Usage**: Monitor CPU/GPU usage to avoid bottlenecks

### 🚨 **Common Issues and Solutions**

#### **Low Success Rate (<5%)**
- **Problem**: Generated code has too many syntax/runtime errors
- **Solutions**: 
  - Increase `timeout_seconds` 
  - Use larger model (`starcoder2-15b`)
  - Reduce problem complexity

#### **No Score Improvement After 200+ Iterations**  
- **Problem**: Search stuck in local optimum
- **Solutions**:
  - Increase `samples_per_prompt` for more diversity
  - Increase `num_samplers` for broader exploration
  - Restart with different random seed

#### **Very Slow Progress**
- **Problem**: Bottleneck in evaluation or generation
- **Solutions**:
  - Check if LLM inference is slow → use faster model
  - Check if evaluation is slow → reduce `timeout_seconds`
  - Increase `num_evaluators` if evaluation is bottleneck

#### **High Memory Usage**
- **Problem**: Too many concurrent processes  
- **Solutions**:
  - Reduce `num_samplers`
  - Reduce `samples_per_prompt`  
  - Use `ExternalProcessSandbox` instead of `ContainerSandbox`

## 🧪 **Experimental Setup Guidelines**

### **Development Phase**
1. Start with fast settings (low iterations, small model)
2. Verify your problem setup works end-to-end
3. Check that score improvements are possible

### **Exploration Phase** 
1. Use balanced settings with visualization enabled
2. Run for 500-1000 iterations to see convergence behavior
3. Monitor metrics and adjust bottlenecks

### **Production Phase**
1. Use optimized settings for your hardware
2. Run longer experiments (1000+ iterations)
3. Save backups regularly for resuming

## 📋 **Configuration File Templates**

Save these as JSON files and use with `--config_file`:

### **development.json** - Quick testing
```json
{
  "model_name": "starcoder-7b:latest",
  "samples_per_prompt": 2, 
  "timeout_seconds": 20,
  "max_iterations": 100,
  "num_samplers": 8,
  "sandbox_type": "ExternalProcessSandbox",
  "output_path": "./dev_experiments/"
}
```

### **production.json** - Full experiments  
```json
{
  "model_name": "starcoder-7b:latest",
  "samples_per_prompt": 4,
  "timeout_seconds": 60, 
  "max_iterations": 1000,
  "num_samplers": 25,
  "sandbox_type": "ExternalProcessSandbox",
  "output_path": "./production_experiments/"
}
```

### **robot_design.json** - Robot morphology
```json
{
  "model_name": "starcoder-7b:latest",
  "samples_per_prompt": 3,
  "timeout_seconds": 120,
  "max_iterations": 600, 
  "num_samplers": 20,
  "sandbox_type": "ExternalProcessSandbox",
  "output_path": "./robot_experiments/"
}
```

## 🎯 **Advanced Tips**

1. **Model Selection**: Start with `starcoder-7b`, upgrade to `starcoder2-15b` if quality issues
2. **Iteration Strategy**: Most progress happens early - don't over-run experiments
3. **Parallel Experiments**: Run multiple configs simultaneously to compare
4. **Resource Management**: Monitor system resources to find optimal parallelism
5. **Backup Strategy**: Enable regular backups for long experiments

Remember: The optimal configuration depends on your specific problem, hardware, and quality requirements. Start with a balanced preset and tune based on the metrics you observe!