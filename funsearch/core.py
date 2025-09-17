# Copyright 2023 DeepMind Technologies Limited
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#    http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
# ==============================================================================

"""A single-threaded implementation of the FunSearch pipeline."""
import logging
import time

from funsearch import code_manipulation


def _extract_function_names(specification: str) -> tuple[str, str]:
  """Returns the name of the function to evolve and of the function to run."""
  run_functions = list(
      code_manipulation.yield_decorated(specification, 'funsearch', 'run'))
  if len(run_functions) != 1:
    raise ValueError('Expected 1 function decorated with `@funsearch.run`.')
  evolve_functions = list(
      code_manipulation.yield_decorated(specification, 'funsearch', 'evolve'))
  if len(evolve_functions) != 1:
    raise ValueError('Expected 1 function decorated with `@funsearch.evolve`.')
  return evolve_functions[0], run_functions[0]


def run(samplers, database, iterations: int = -1, metrics_tracker=None):
  """Launches a FunSearch experiment."""
  
  iteration_count = 0
  last_summary_time = time.time()
  summary_interval = 300  # Show summary every 5 minutes
  
  try:
    # This loop can be executed in parallel on remote sampler machines. As each
    # sampler enters an infinite loop, without parallelization only the first
    # sampler will do any work.
    while iterations != 0:
      for s in samplers:
        try:
          s.sample()
          iteration_count += 1
          
          # Periodic progress updates
          current_time = time.time()
          if current_time - last_summary_time >= summary_interval:
            if metrics_tracker:
              print(f"\n⏱️  Progress Update (Iteration {iteration_count}):")
              print("-" * 50)
              metrics_tracker.print_summary()
            last_summary_time = current_time
            
        except Exception as sample_error:
          # CRITICAL: Save the last LLM response that caused the crash
          try:
            # Find the LLM instance and save its last response
            llm_model = getattr(s, '_llm', None)
            if llm_model and hasattr(llm_model, 'save_crash_debug_info'):
              llm_model.save_crash_debug_info()
              print(f"💾 Saved crash debug info with last LLM response")
          except:
            pass  # Don't crash while trying to debug a crash
          
          # CRITICAL: Don't let a single sample crash the entire system
          error_msg = f"Sample processing crashed at iteration {iteration_count}: {str(sample_error)}"
          logging.error(error_msg)
          logging.error(f"Exception type: {type(sample_error)}")
          
          # Log to metrics if available
          if metrics_tracker:
            metrics_tracker.log_error("system", error_msg)
            
          # Continue with next sampler instead of crashing entirely
          print(f"⚠️  WARNING: Sample processing failed but continuing: {str(sample_error)}")
          iteration_count += 1  # Still count as an iteration
          
      if iterations > 0:
        iterations -= 1
  except KeyboardInterrupt:
    logging.info("Keyboard interrupt. Stopping.")
  except Exception as fatal_error:
    # CRITICAL: Save crash debug info for fatal errors too
    try:
      for s in samplers:
        llm_model = getattr(s, '_llm', None)
        if llm_model and hasattr(llm_model, 'save_crash_debug_info'):
          llm_model.save_crash_debug_info()
      print(f"💾 Saved crash debug info for fatal error")
    except:
      pass  # Don't crash while trying to debug a crash
    
    # CRITICAL: Log any fatal system errors with full details
    logging.error(f"FATAL SYSTEM ERROR: {str(fatal_error)}")
    logging.error(f"Error type: {type(fatal_error)}")
    
    if metrics_tracker:
      metrics_tracker.log_error("fatal", str(fatal_error))
      
    print(f"🔥 FATAL ERROR: {str(fatal_error)}")
    raise  # Re-raise so user knows system failed
  database.backup()

