# Interactive Quick Start Demo

## Enhanced quick_start.sh Features

The `quick_start.sh` script now provides a fully interactive experience for running FunSearch experiments.

### 🎯 **Experiment Selection**

When you run `./quick_start.sh`, you'll see:

```
🎯 Select Your Experiment:
==========================

🎮 CONTROL POLICY SYNTHESIS:
  1) Pendulum Swing-Up     - Learn to balance an inverted pendulum
  2) Ball-in-Cup          - Learn to catch a ball with a cup

🤖 ROBOT MORPHOLOGY DESIGN:  
  3) Robot Grammar (Prog) - Evolve robot designs using rule sequences
  4) Robot Grammar (List) - Generate complete robot designs as lists

⚙️  CONFIGURATION:
  5) Custom experiment    - Enter your own parameters

Choose experiment (1-5):
```

### ⚙️ **Configuration Options**

After selecting an experiment:

```
⚙️  Configuration Options:
=========================
  1) Use example_config.json (recommended)
  2) Use default settings
  3) Custom configuration

Choose configuration (1-3):
```

- **Option 1**: Uses the optimized `example_config.json` with good defaults
- **Option 2**: Uses built-in defaults (faster setup)
- **Option 3**: Interactive custom configuration (model, samplers, iterations)

### 🎨 **Visualization Control**

```
🎨 Enable visualization plots? (y/n):
```

- **Yes**: Generates comprehensive plots and metrics visualization
- **No**: Faster execution without plot generation

### 📋 **Experiment Summary**

Before running, you get a clear summary:

```
🎯 Experiment Summary:
=====================
  Description: Pendulum Swing-Up
  Spec file:   examples/dm_control_swingup_spec.py
  Input args:  1
  Timeout:     60s
  Config:      --config_file example_config.json
  Plots:       Enabled
  Output:      /path/to/your/data/

🚀 Start experiment? (y/n):
```

## Example Usage Flows

### 🔥 **Quick Control Experiment**
1. Run `./quick_start.sh`
2. Choose `1` (Pendulum Swing-Up)
3. Choose `1` (example_config.json)
4. Choose `y` (enable plots)
5. Choose `y` (start experiment)

Result: Runs pendulum control learning with optimized settings and full visualization.

### 🤖 **Robot Design Experiment**  
1. Run `./quick_start.sh`
2. Choose `3` (Robot Grammar Program-based)
3. Choose `1` (example_config.json)
4. Choose `y` (enable plots)  
5. Choose `y` (start experiment)

Result: Evolves robot morphologies using the robogrammar system with comprehensive logging.

### ⚡ **Fast Test Run**
1. Run `./quick_start.sh`
2. Choose `2` (Ball-in-Cup)
3. Choose `2` (default settings)
4. Choose `n` (no plots)
5. Choose `y` (start experiment)

Result: Quick experiment run without visualization for faster execution.

### 🔧 **Custom Advanced Setup**
1. Run `./quick_start.sh`
2. Choose `5` (Custom experiment)
3. Enter custom spec file and parameters
4. Choose `3` (Custom configuration)
5. Set model, samplers, iterations
6. Configure visualization
7. Review and start

Result: Fully customized experiment with your exact specifications.

## Output and Results

After completion, the script shows:

```
🎉 Experiment completed successfully!

📊 Check your results:
   ls -la data/
   ls -la data/*/plots/

📈 View metrics:
   cat data/*/experiment_metrics.json
   cat data/*/metrics.log

🚀 Run more experiments:
   ./quick_start.sh                    # Run this script again
   docker run --network host -it -v $(pwd)/data:/workspace/data funsearch
```

## Benefits of the Interactive System

1. **No command memorization**: User-friendly menus instead of complex CLI commands
2. **All experiments accessible**: Both control and robot design experiments in one interface  
3. **Configuration flexibility**: From simple defaults to advanced custom setups
4. **Visual feedback**: Clear progress indicators and result locations
5. **Data mapping clarity**: Explicitly shows where results are saved
6. **Repeatable workflows**: Easy to run multiple experiments back-to-back
7. **Error handling**: Clear feedback if something goes wrong

This makes the enhanced FunSearch system accessible to users at all experience levels!