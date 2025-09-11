# FunSearch: Synthesizing Interpretable Control Policies

This repo contains an enhanced version of the code associated to the paper "Synthesizing Interpretable Control Policies through Large Language Model Guided Search".

## 🚀 Quick Start

```bash
# One-command setup: Docker + Ollama + Networking + Model pulling
./quick_start.sh
```

## 📁 Project Structure (Organized)

```
├── 📄 quick_start.sh           # Main entry point
├── 📄 CLAUDE.md                # Complete project documentation
├── 📄 Dockerfile               # Container configuration
│
├── 📂 funsearch/               # Core FunSearch implementation
├── 📂 examples/                # Control policy examples (pendulum, ball-cup)
├── 📂 robot_search/            # Robot morphology design examples
│
├── 📂 config/                  # Configuration files
├── 📂 scripts/                 # Utility scripts
├── 📂 tests/                   # Test scripts and validation
└── 📂 docs/                    # Documentation
```

## Reference

If you use this code in an academic context, please cite the publication:

```
@article{bosio2024synthesizing,
  title={Synthesizing Interpretable Control Policies through Large Language Model Guided Search},
  author={Bosio, Carlo and Mueller, Mark W},
  journal={arXiv preprint arXiv:2410.05406},
  year={2024}
}
```

## Enhanced Usage

In our implementation, the LLM we use is [Starcoder2](https://github.com/bigcode-project/starcoder2) through the [Ollama](https://ollama.com/) API. We run the model locally on a RTX3090 GPU. As an alternative, the OpenAI APIs can also be used. We define some model hyperparameters in the `Modelfile`.
Once Ollama is installed, to instantiate the model, run:
```
ollama create starcoder2:control -f Modelfile
```
We run the algorithm on Docker. The implementation is taken from [this](https://github.com/jonppe/funsearch) repo, which is itself a fork from the DeepMind [FunSearch](https://github.com/google-deepmind/funsearch) repo.

### Enhanced Docker Usage with Auto-Configuration

```bash
# Enhanced one-command setup (recommended)
./quick_start.sh

# Manual Docker usage with proper networking
docker build . -t funsearch
docker run --rm -v ./data:/workspace/data funsearch \
  funsearch run examples/dm_control_swingup_spec.py 1 \
  --config_file config/docker_config.json

# Or with explicit parameters (no config file needed)
docker run --rm -v ./data:/workspace/data funsearch \
  funsearch run examples/dm_control_swingup_spec.py 1 \
  --model_name gpt-oss:20b --ollama_host host.docker.internal \
  --timeout 60 --enable_plots --sandbox_type ExternalProcessSandbox
```

### Key Enhancements

- ✅ Auto-generated regex patterns (no manual regex selection needed)
- ✅ Cross-platform Docker networking (works on macOS, Linux, Windows)
- ✅ Comprehensive configuration system with JSON files
- ✅ Model availability checking before execution
- ✅ Enhanced metrics tracking and visualization
- ✅ Organized project structure for better maintainability
You should see output something like

```
INFO:root:Writing logs to data/1704956206
INFO:absl:Best score of island 0 increased to 2048
INFO:absl:Best score of island 1 increased to 2048
INFO:absl:Best score of island 2 increased to 2048
INFO:absl:Best score of island 3 increased to 2048
INFO:absl:Best score of island 4 increased to 2048
INFO:absl:Best score of island 5 increased to 2048
INFO:absl:Best score of island 6 increased to 2048
INFO:absl:Best score of island 7 increased to 2048
INFO:absl:Best score of island 8 increased to 2048
INFO:absl:Best score of island 9 increased to 2048
INFO:absl:Best score of island 5 increased to 2053
INFO:absl:Best score of island 1 increased to 2049
INFO:absl:Best score of island 8 increased to 2684
^C^CINFO:root:Keyboard interrupt. Stopping.
INFO:absl:Saving backup to data/backups/program_db_priority_1704956206_0.pickle.
```

## 📖 Documentation

- **[CLAUDE.md](CLAUDE.md)** - Complete project overview and technical details
- **[docs/USAGE_GUIDE.txt](docs/USAGE_GUIDE.txt)** - Detailed usage instructions
- **[docs/CONFIGURATION_TUNING_GUIDE.md](docs/CONFIGURATION_TUNING_GUIDE.md)** - Parameter tuning guide
- **[docs/QUICK_START_DEMO.md](docs/QUICK_START_DEMO.md)** - Demo walkthrough

## 🧪 Testing

```bash
# Test the complete refactored system
python tests/test_refactored_system.py

# Test Docker networking configurations
python tests/test_docker_networking.py

# Test Ollama model configurations
python tests/test_ollama_configs.py

# Test model format compatibility
python tests/test_model_format.py
```

## Tests
If you are interested in seeing the performances of the policies presented in the paper, just run the scripts in the `/dm_control_tests` folder.

For more implementation details, check [this](https://github.com/jonppe/funsearch) repo. The original research work can be found at

> Romera-Paredes, B. et al. [Mathematical discoveries from program search with large language models](https://www.nature.com/articles/s41586-023-06924-6). *Nature* (2023)

## Contact
Please contact c.bosio@berkeley.edu if you have questions.
