# Synthesizing Interpretable Control Policies

This repository implements a modified version of Google DeepMind's FunSearch algorithm for synthesizing interpretable control policies using Large Language Models (LLMs). The work is based on the paper "Synthesizing Interpretable Control Policies through Large Language Model Guided Search" by Bosio & Mueller (2024).

## Overview

This is an evolutionary code generation system that uses LLMs to iteratively improve control policies for robotics and control tasks. The system combines:
- **FunSearch Algorithm**: Google's technique for using LLMs to discover mathematical functions
- **Control Policy Synthesis**: Applied to control problems like pendulum swing-up and robot design
- **Interpretable Code Generation**: Produces human-readable control policies rather than black-box neural networks

## Key Components

### Core FunSearch Pipeline (`funsearch/`)
- **`core.py`**: Main execution loop that runs samplers and evaluators
- **`sampler.py`**: Generates code variations using LLM prompts
- **`evaluator.py`**: Tests generated code and scores performance
- **`programs_database.py`**: Maintains population of evolved programs across "islands"
- **`sandbox.py`**: Safe execution environment for generated code

### Model Interface
- Uses **Starcoder2** model via Ollama API (locally hosted on RTX3090)
- Alternative support for OpenAI APIs
- Configured in `Modelfile` with specific hyperparameters

### Example Applications

#### 1. Control Problems (`examples/`)
- **`dm_control_swingup_spec.py`**: Pendulum swing-up task using DeepMind Control Suite
- **`dm_control_ballcup_spec.py`**: Ball-in-cup manipulation task
- Both evolve simple mathematical control policies (not neural networks)

#### 2. Robot Design (`robot_search/`)
- **`robogrammar_program_search_spec.py`**: Evolves robot morphologies using rule sequences
- Integrates with RoboGrammar API for physics simulation
- Generates integer sequences that define robot structure

## How It Works

### 1. Template Definition
Each problem defines:
- `@funsearch.run`: Evaluation function that scores a candidate solution
- `@funsearch.evolve`: Template function to be evolved by the LLM
- Regex patterns for parsing generated code

### 2. Evolutionary Process
1. **Sampling**: LLM generates variations of the current best functions
2. **Evaluation**: New functions are tested on problem-specific metrics
3. **Selection**: Best performers are kept in population "islands"
4. **Iteration**: Process repeats, building on successful variations

### 3. Code Generation Features
- Maintains multiple "islands" of solutions for diversity
- Supports function versioning (e.g., `policy_v1`, `policy_v2`)
- Handles syntax errors and partial code generations gracefully
- Logs all prompts and responses for analysis

## Example Usage

### Pendulum Control
```python
@funsearch.evolve
def policy(obs: np.ndarray) -> float:
    """Returns an action between -1 and 1.
    obs size is 3: [cos_theta, sin_theta, angular_velocity]
    """
    x1 = np.arctan2(-obs[1], obs[0])  # theta
    x2 = obs[2]                       # angular_velocity
    
    # LLM will evolve this control law
    action = 0.0  # Starting point
    return action
```

### Robot Design
```python
@funsearch.evolve
def robot(input_list: List[int]) -> int:
    """Returns next grammar rule (0-20) or -1 to end sequence"""
    # LLM evolves logic to build robot morphology
    return 0  # Starting point
```

## Technical Details

### Regex Patterns
The system uses regex patterns to extract generated functions:
- **Control policies**: `def policy_v\d\(.*?\) -> float:`
- **Robot rules**: `def robot_v\d\(input_list: List\[int\]\) -> int:`

### Evaluation Metrics
- **Pendulum**: Reward based on upright angle and energy efficiency
- **Ball-in-cup**: Task completion and control smoothness  
- **Robot design**: Distance traveled on terrain tasks

### Safety & Parsing
- AST parsing ensures syntactically valid Python
- Sandboxed execution prevents system damage
- Timeout mechanisms for long-running evaluations
- Graceful handling of malformed LLM outputs

## Running the System

### Quick Start (Recommended)
```bash
# One-command setup: Docker + Ollama + Networking + Model pulling
./quick_start.sh
```

### Manual Docker Setup
```bash
# Build Docker container
docker build . -t funsearch

# Linux/WSL: Use host networking
docker run --network host -it -v ./data:/workspace/data funsearch
funsearch run examples/dm_control_swingup_spec.py 1

# macOS/Windows: Use bridge networking with host.docker.internal
docker run -it -v ./data:/workspace/data funsearch
funsearch run examples/dm_control_swingup_spec.py 1 --ollama_host host.docker.internal

# Custom Ollama server
funsearch run examples/dm_control_swingup_spec.py 1 --ollama_host 192.168.1.100 --ollama_port 8080
```

### Configuration Files
```bash
# Use JSON configuration
funsearch run examples/dm_control_swingup_spec.py 1 --config_file docker_config.json

# Check model availability
funsearch check_models --ollama_host host.docker.internal
```

## Key Files for Understanding
- **`funsearch/__main__.py`**: CLI entry point and configuration
- **`examples/dm_control_swingup_spec.py`**: Complete control policy example
- **`funsearch/evaluator.py`**: Code parsing and evaluation logic
- **`funsearch/sampler.py`**: LLM interface and prompt management

This system demonstrates how LLMs can be used for automated programming in scientific computing, producing interpretable solutions rather than opaque neural networks.

## Recent Refactoring (Enhanced Version)

The system has been significantly refactored to improve usability and monitoring:

### 🔧 New Features

#### 1. Auto-Generated Regex Patterns
- **No more manual regex patterns**: The system automatically generates regex patterns from `@funsearch.evolve` function signatures
- **Spec files simplified**: Removed hardcoded `METHOD_MATCHER`, `METHOD_NAME_MATCHER`, and `method_str` variables
- **Type-aware pattern generation**: Automatically handles different return types (`float`, `int`, `List[int]`, etc.)

#### 2. Enhanced Configuration System
```python
# Simple programmatic configuration
config = FunSearchConfig(
    model_name="starcoder2:control",
    timeout_seconds=60,
    num_samplers=20,
    max_iterations=1000
)

# Or load from JSON file
funsearch run examples/dm_control_swingup_spec.py 1 --config_file example_config.json
```

#### 3. Comprehensive Metrics & Visualization
- **Real-time tracking**: Programs generated, syntax errors, execution success rates
- **LLM metrics**: Token usage, response times, API call statistics
- **Performance visualization**: Auto-generated plots showing score evolution, success rates, error breakdowns
- **Island analysis**: Per-island performance comparison
- **Experiment logging**: Detailed logs with timestamps and categorized events

#### 4. Enhanced CLI Interface
```bash
# New options for better control
funsearch run examples/dm_control_swingup_spec.py 1 \
  --timeout 60 \
  --samplers 20 \
  --enable_plots \
  --config_file config.json
```

### 🎯 Key Improvements

#### Ease of Configuration
- **Before**: Hardcoded timeouts, model names scattered across files
- **After**: Centralized configuration with JSON support and CLI overrides

#### Regex Pattern Management  
- **Before**: Manual regex patterns in each spec file, error-prone
- **After**: Automatic generation from function signatures, impossible to get wrong

#### Monitoring & Debugging
- **Before**: Basic logging, hard to track experiment progress
- **After**: Comprehensive metrics, real-time plots, detailed error categorization

#### Error Handling
- **Before**: Silent failures, difficult debugging
- **After**: Detailed error tracking with context, timeout handling, syntax validation

### 📊 Metrics Dashboard
The system now tracks and visualizes:
- **Pipeline Success Rates**: Generated → Syntax Valid → Executed → Successful → Registered
- **Score Evolution**: Real-time performance improvement over time
- **LLM Performance**: Response times, token usage, call frequency
- **Error Analysis**: Breakdown of syntax, runtime, and timeout errors
- **Island Comparison**: Performance across different population islands

### 🐳 Docker & Networking Features
- **Automatic networking detection**: Chooses optimal Docker networking for your platform
- **Cross-platform Ollama access**: Works on Linux (host networking), macOS/Windows (bridge)
- **Configurable Ollama endpoints**: Support for remote Ollama servers
- **Model availability checking**: Validates models before starting experiments
- **Complete container management**: Auto cleanup, rebuilding, and setup

### 🚀 Usage Examples

#### Basic Usage (Auto-configured)
```bash
# Everything auto-configured from spec file
funsearch run examples/dm_control_swingup_spec.py 1 --enable_plots
```

#### Advanced Configuration
```bash
# Custom settings with visualization
funsearch run examples/dm_control_swingup_spec.py 1 \
  --model_name "deepseek-coder" \
  --timeout 120 \
  --samplers 25 \
  --iterations 500 \
  --enable_plots
```

#### Programmatic Usage
```python
from funsearch.funsearch_config import FunSearchConfig
from funsearch.metrics_tracker import MetricsTracker

# Load and auto-configure from spec
with open("examples/dm_control_swingup_spec.py") as f:
    spec = f.read()
    
config = FunSearchConfig.from_spec_file(spec, 
    model_name="custom-model",
    timeout_seconds=90,
    enable_plots=True
)

# Metrics are automatically tracked and saved
```

This refactored system provides much better observability, configuration flexibility, and maintainability while preserving all the original FunSearch functionality.