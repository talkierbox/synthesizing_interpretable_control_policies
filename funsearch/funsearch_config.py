"""Enhanced configuration system for FunSearch with auto-generated regex patterns."""

import re
import ast
from typing import Dict, Any, Pattern
from dataclasses import dataclass, field


@dataclass
class FunSearchConfig:
    """Centralized configuration for FunSearch experiments.
    
    This class contains all the key parameters that control how FunSearch runs.
    Adjusting these settings can significantly impact performance, quality, and runtime.
    """
    
    # =============================================================================
    # MODEL SETTINGS - Control the LLM that generates code variations
    # =============================================================================
    
    model_name: str = "starcoder-7b:latest"
    """Name of the LLM model to use for code generation.
    
    Effect on performance:
    - Larger models (15B, 34B) → Better code quality, slower generation
    - Smaller models (7B, 3B) → Faster generation, may need more iterations
    - Different model families have different coding styles and capabilities
    
    Common options:
    - "starcoder-7b:latest" (default): Good balance of speed and quality
    - "starcoder2:control": Optimized for control tasks (if available)
    - "deepseek-coder": Alternative code-focused model
    - "gpt-3.5-turbo-instruct": OpenAI model (requires API key)
    """
    
    samples_per_prompt: int = 2
    """Number of code variations to generate per prompt.
    
    Effect on exploration:
    - Higher values (4-8) → More diverse exploration, slower per iteration
    - Lower values (1-2) → Faster iterations, may get stuck in local optima
    - Recommended: 2-4 for most experiments
    
    Memory impact: Higher values increase memory usage and API costs.
    """
    
    # =============================================================================
    # OLLAMA SETTINGS - Control connection to local Ollama server
    # =============================================================================
    
    ollama_host: str = "localhost"
    """Hostname or IP address of the Ollama server.
    
    Common configurations:
    - "localhost" (default): Local Ollama instance
    - "127.0.0.1": Alternative local address
    - "192.168.1.100": Remote Ollama server on LAN
    - "ollama-server": Docker service name in container setups
    
    Network considerations:
    - Ensure the host is accessible from where FunSearch runs
    - For Docker setups, use appropriate service names or host networking
    """
    
    ollama_port: int = 11434
    """Port number for the Ollama API server.
    
    Default configuration:
    - 11434: Standard Ollama port (default)
    
    Custom configurations:
    - Change if you're running Ollama on a non-standard port
    - Useful for multiple Ollama instances or port conflicts
    - Must match the port Ollama is actually listening on
    
    Verification: Check with 'ollama serve' output or 'netstat -tlnp | grep ollama'
    """
    
    # =============================================================================
    # EXECUTION SETTINGS - Control how long and how hard the search runs
    # =============================================================================
    
    timeout_seconds: int = 30
    """Maximum time allowed for each generated program to execute.
    
    Effect on reliability:
    - Too low (10-20s) → May timeout on complex problems, missing good solutions
    - Too high (120s+) → Wastes time on infinite loops or very slow code
    - Recommended: 30-60s for most control tasks, 60-120s for robot design
    
    Problem-specific tuning:
    - Simple control (pendulum): 30s sufficient
    - Complex control (humanoid): 60-90s recommended  
    - Robot morphology: 90-180s (physics simulation overhead)
    """
    
    max_iterations: int = -1
    """Maximum number of sampling iterations to run (-1 = unlimited).
    
    Effect on convergence:
    - -1 (unlimited) → Run until manually stopped, best for exploration
    - Low values (100-500) → Quick experiments, may not find optimal solutions
    - High values (1000+) → Long runs, diminishing returns after convergence
    
    Stopping criteria: Most improvement happens in first 200-1000 iterations.
    Monitor metrics to decide when to stop manually.
    """
    
    num_samplers: int = 15
    """Number of parallel sampling processes.
    
    Effect on speed and diversity:
    - Higher values (20-50) → Faster overall progress, more diverse search
    - Lower values (5-10) → Less CPU usage, more focused search
    - Optimal range: 10-25 for most hardware setups
    
    Hardware considerations:
    - Each sampler uses ~1 CPU core worth of LLM inference
    - GPU memory scales with concurrent samplers
    - Balance with your available compute resources
    """
    
    num_evaluators: int = 1
    """Number of parallel evaluation processes.
    
    Effect on throughput:
    - Usually 1 is sufficient since evaluation is typically fast
    - Increase to 2-4 only if evaluation is slow (complex physics, long episodes)
    - More evaluators = more CPU/GPU usage for simulation
    
    When to increase: If you see evaluation becoming the bottleneck.
    """
    
    # =============================================================================
    # SANDBOX SETTINGS - Control how generated code is safely executed
    # =============================================================================
    
    sandbox_type: str = "ContainerSandbox"
    """Type of sandbox for safe code execution.
    
    Available options:
    - "ContainerSandbox": Isolated Docker containers (safest, slower)
    - "ExternalProcessSandbox": Separate processes (faster, less isolation)
    
    Security vs Speed tradeoff:
    - ContainerSandbox: Maximum isolation, slight overhead
    - ExternalProcessSandbox: Faster execution, relies on OS process isolation
    
    Recommended: "ExternalProcessSandbox" for trusted environments,
    "ContainerSandbox" for maximum safety.
    """
    
    # =============================================================================
    # OUTPUT SETTINGS - Control where results and logs are saved
    # =============================================================================
    
    output_path: str = "./data/"
    """Directory where all experiment results are saved.
    
    Directory structure created:
    output_path/
    ├── TIMESTAMP/                  # Each experiment gets unique timestamp folder
    │   ├── experiment_metrics.json # Detailed metrics and statistics
    │   ├── metrics.log             # Human-readable progress log
    │   ├── plots/                  # Visualization plots (if enabled)
    │   ├── prompt_*.log            # All prompts sent to LLM
    │   ├── response_*.log          # All responses from LLM
    │   ├── sandbox*/               # Execution logs and debug info
    │   ├── best_program_*.py       # Best evolved programs per island
    │   └── backups/                # Database snapshots for resuming
    
    Docker considerations: When using Docker, ensure this path is mounted
    to host filesystem via -v ./data:/workspace/data
    """
    
    # Auto-generated regex patterns (populated automatically)
    method_matcher: Pattern = field(init=False)
    method_name_matcher: Pattern = field(init=False)
    method_str: str = field(init=False)
    
    def __post_init__(self):
        """Initialize auto-generated fields after object creation."""
        # These will be set by auto_configure_from_spec()
        self.method_matcher = None
        self.method_name_matcher = None
        self.method_str = None
    
    @classmethod
    def from_spec_file(cls, spec_content: str, **overrides) -> 'FunSearchConfig':
        """Create configuration from specification file content."""
        config = cls(**overrides)
        config.auto_configure_from_spec(spec_content)
        return config


def auto_generate_regex_patterns(function_name: str, function_signature: str) -> Dict[str, Any]:
    """Auto-generate regex patterns from function signature.
    
    Args:
        function_name: Base name of the function (e.g., 'policy', 'robot')
        function_signature: Full function signature (e.g., 'policy(obs: np.ndarray) -> float:')
    
    Returns:
        Dictionary containing method_str, method_matcher, and method_name_matcher
    """
    try:
        # Parse the function signature to extract components
        func_ast = ast.parse(f"def {function_signature}\n    pass")
        func_def = func_ast.body[0]
        
        # Get the arguments string (for potential future use)
        # args_str = ast.unparse(func_def.args)
        
        # Get the return type
        return_type = ast.unparse(func_def.returns) if func_def.returns else ".*?"
        
        # Escape special regex characters in the return type
        return_type_escaped = re.escape(return_type).replace(r'\*', r'.*')
        
        # Create regex patterns
        method_str = f"def {function_name}_v"
        
        # Build the method matcher regex
        # This matches: def function_name_v<digit>(args) -> return_type: <function body>
        method_matcher_pattern = (
            rf"def {function_name}_v\d\("
            rf".*?\) -> {return_type_escaped}:"
            r"(?:\s*(?:[ \t]*(?!def|#|`|').*(?:\n|$)))+"
        )
        method_matcher = re.compile(method_matcher_pattern)
        
        # Method name matcher (just the function name with version)
        method_name_pattern = rf"{function_name}_v\d+"
        method_name_matcher = re.compile(method_name_pattern)
        
        return {
            'method_str': method_str,
            'method_matcher': method_matcher,
            'method_name_matcher': method_name_matcher
        }
        
    except Exception as e:
        raise ValueError(f"Failed to parse function signature '{function_signature}': {e}")


def extract_function_info_from_spec(spec_content: str) -> Dict[str, str]:
    """Extract function name and signature from @funsearch.evolve decorated function."""
    try:
        tree = ast.parse(spec_content)
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Check if this function has @funsearch.evolve decorator
                for decorator in node.decorator_list:
                    if (isinstance(decorator, ast.Attribute) and 
                        hasattr(decorator.value, 'id') and
                        decorator.value.id == 'funsearch' and 
                        decorator.attr == 'evolve'):
                        
                        # Extract function name and signature
                        func_name = node.name
                        args_str = ast.unparse(node.args)
                        return_type_str = ast.unparse(node.returns) if node.returns else None
                        
                        # Build the signature string
                        signature = f"{func_name}({args_str})"
                        if return_type_str:
                            signature += f" -> {return_type_str}:"
                        else:
                            signature += ":"
                            
                        return {
                            'function_name': func_name,
                            'signature': signature
                        }
        
        raise ValueError("No function decorated with @funsearch.evolve found in specification")
        
    except Exception as e:
        raise ValueError(f"Failed to parse specification: {e}")


def auto_configure_from_spec(config: FunSearchConfig, spec_content: str) -> None:
    """Auto-configure regex patterns from specification content."""
    try:
        # Extract function info from the @funsearch.evolve decorated function
        func_info = extract_function_info_from_spec(spec_content)
        
        # Generate regex patterns
        patterns = auto_generate_regex_patterns(
            func_info['function_name'], 
            func_info['signature']
        )
        
        # Set the patterns on the config object
        config.method_str = patterns['method_str']
        config.method_matcher = patterns['method_matcher']
        config.method_name_matcher = patterns['method_name_matcher']
        
    except Exception as e:
        raise ValueError(f"Failed to auto-configure from specification: {e}")


# Monkey patch the auto_configure method onto FunSearchConfig
FunSearchConfig.auto_configure_from_spec = auto_configure_from_spec