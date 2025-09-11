FROM docker.io/python:3.11.6

WORKDIR /workspace

# Use PDM to keep track of exact versions of dependencies
RUN pip install pdm
COPY pyproject.toml README.md pdm.lock ./
# install dependencies first. PDM also creates a /workspace/.venv here.
ENV PATH="/workspace/.venv/bin:$PATH"
RUN pdm install  --no-self

# Install visualization dependencies for metrics tracking
RUN pip install matplotlib==3.8.2 seaborn==0.13.0

COPY examples ./examples
COPY funsearch ./funsearch
COPY config/ ./config/
COPY tests/test_refactored_system.py ./tests/

RUN pip install --no-deps . 
RUN llm install llm-ollama
RUN pip install mujoco==3.2.4 
RUN pip install dm_control==1.0.24

# Create data directory for experiments
RUN mkdir -p /workspace/data

# Test the refactored system
RUN python tests/test_refactored_system.py

# if running the container
RUN rm -r ./funsearch ./build
CMD /bin/bash

# Enhanced debugging options
# RUN pip install debugpy
<<<<<<< Updated upstream
# CMD ["python", "-Xfrozen_modules=off", "-m", "debugpy", "--listen", "0.0.0.0:5678", "--wait-for-client", "funsearch", "run", "examples/inv_pendulum_spec.py", "0.6", "--sandbox_type", "ExternalProcessSandbox"]
=======
# CMD ["python", "-Xfrozen_modules=off", "-m", "debugpy", "--listen", "0.0.0.0:5678", "--wait-for-client", "funsearch", "run", "examples/dm_control_swingup_spec.py", "1", "--sandbox_type", "ExternalProcessSandbox", "--enable_plots"]

# Quick test commands for the refactored system:
# docker run --network host -it -v ./data:/workspace/data funsearch
# funsearch run examples/dm_control_swingup_spec.py 1 --enable_plots --timeout 60
# funsearch run examples/dm_control_swingup_spec.py 1 --config_file example_config.json --enable_plots
>>>>>>> Stashed changes
