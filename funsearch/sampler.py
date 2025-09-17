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

"""Class for sampling new programs."""
from collections.abc import Collection, Sequence

import llm
import numpy as np

from funsearch import evaluator
from funsearch import programs_database


class LLM:
  """Language model that predicts continuation of provided source code."""

  def __init__(self, samples_per_prompt: int, model: llm.Model, log_path=None, metrics_tracker=None) -> None:
    self._samples_per_prompt = samples_per_prompt
    self.model = model
    self.prompt_count = 0
    self.log_path = log_path
    self.metrics_tracker = metrics_tracker
    # Keep track of last response for crash debugging
    self.last_prompt = None
    self.last_response = None
    self.last_prompt_count = None

  def _draw_sample(self, prompt: str) -> str:
    """Returns a predicted continuation of `prompt`."""
    import time
    start_time = time.time()
    response = self.model.prompt(prompt)
    response_time = time.time() - start_time
    
    # Store last response for crash debugging (lightweight - just keep in memory)
    self.last_prompt = prompt
    self.last_response = response
    self.last_prompt_count = self.prompt_count
    
    # Log metrics
    if self.metrics_tracker:
      self.metrics_tracker.log_llm_call(
        prompt_length=len(prompt.split()),
        response_length=len(str(response).split()),
        response_time=response_time
      )
    
    self._log(prompt, response, self.prompt_count)
    self.prompt_count += 1
    return response

  def draw_samples(self, prompt: str) -> Collection[str]:
    """Returns multiple predicted continuations of `prompt`.""" # (2)
    return [self._draw_sample(prompt) for _ in range(self._samples_per_prompt)]

  def save_crash_debug_info(self):
    """Save the last LLM response when system crashes - only called on crash."""
    if self.log_path is not None:  # Allow None responses to be logged since they can cause crashes
      try:
        # Save the response that likely caused the crash
        with open(self.log_path / f"CRASH_last_response_{self.last_prompt_count}.log", "w") as f:
          f.write(f"=== CRASH DEBUG INFO ===\n")
          f.write(f"RESPONSE TYPE: {type(self.last_response)}\n")
          f.write(f"RESPONSE REPR: {repr(self.last_response)}\n") 
          f.write(f"RESPONSE STR: {str(self.last_response)}\n")
          f.write(f"PROMPT COUNT: {self.last_prompt_count}\n\n")
          f.write(f"=== PROMPT THAT GENERATED THIS RESPONSE ===\n")
          f.write(self.last_prompt or "No prompt recorded")
      except Exception as e:
        # Don't crash while trying to debug a crash
        import logging
        logging.error(f"Failed to save crash debug info: {e}")

  def _log(self, prompt: str, response: str, index: int):
    if self.log_path is not None:
      with open(self.log_path / f"prompt_{index}.log", "a") as f: # saves the prompt in file
        f.write(prompt)
      with open(self.log_path / f"response_{index}.log", "a") as f:
        f.write(str(response))


class Sampler:
  """Node that samples program continuations and sends them for analysis."""

  def __init__(
      self,
      database: programs_database.ProgramsDatabase,
      evaluators: Sequence[evaluator.Evaluator],
      model: LLM,
  ) -> None:
    self._database = database
    self._evaluators = evaluators
    self._llm = model

  def sample(self):
    """Continuously gets prompts, samples programs, sends them for analysis."""
    prompt = self._database.get_prompt()
    samples = self._llm.draw_samples(prompt.code)
    # This loop can be executed in parallel on remote evaluator machines.
    for sample in samples:
      chosen_evaluator = np.random.choice(self._evaluators)
      chosen_evaluator.analyse(
          sample, prompt.island_id, prompt.version_generated)
