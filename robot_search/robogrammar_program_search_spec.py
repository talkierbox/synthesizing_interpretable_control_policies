# @funsearch.documentation: "docs/specs/rbg_search_2.txt"

import funsearch
from typing import List
import requests
import math
import numpy as np

# Note: Regex patterns are now auto-generated from the @funsearch.evolve function signature
# No need to manually define METHOD_MATCHER, METHOD_NAME_MATCHER, or method_str

@funsearch.run
def evaluate_robot(task="RidgedTerrainTask") -> float:
  """Returns the best reward managed by the robot design. Done via calling the robogrammar API
  """
  rule_seq = [0] # Starting with 0
  filter_after_each_entry = False
  rule_gen_max_depth = 25
  
  def filter(input_list: List[int]) -> List[int]:
      return [k for k in input_list if k in range(0, 20)]
  
  i = 0
  while i < rule_gen_max_depth and rule_seq[-1] != -1:
    rule_seq.append(robot(rule_seq[:]))
    if filter_after_each_entry and rule_seq[-1] != -1:
        rule_seq = filter(rule_seq)
    i += 1 
  
  final_rule_seq = filter(rule_seq) # Filter the rule sequence
  
  # Detect if running in Docker and use appropriate host
  url = "http://host.docker.internal:5555/simulate"  # macOS/Windows bridge
  payload = {
      "task": task,
      "grammar_file": "data/designs/grammar_apr30.dot",
      "rule_sequence": final_rule_seq,
      "jobs": 8,
      "optim": True,
      "episodes": 1, # using multiple episodes causes FCValueEstimator to crash apparently --- keep at 1
      "episode_len": 30
   }
  response = requests.post(url, json=payload)
  data = response.json()
  optimization_result = data["distance_travelled"]
  
  # Store the robot design globally for metrics tracking
  # This is a hack to pass the robot design to the metrics tracker
  global _last_robot_design
  _last_robot_design = final_rule_seq
  
  return optimization_result

# Global variable to store the last robot design for metrics tracking
_last_robot_design = None

@funsearch.evolve
def robot(input_list: List[int]) -> int:
  """Returns the next number that should be appended to this sequence. Return -1 to stop the sequence. The sequence always starts as just [0]"""
  
  return 0