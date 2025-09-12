# @funsearch.documentation: "docs/specs/robogrammar_list_search_documentation.txt"
import funsearch
from typing import List
import requests

# Note: Regex patterns are now auto-generated from the @funsearch.evolve function signature
# No need to manually define METHOD_MATCHER, METHOD_NAME_MATCHER, or method_str

@funsearch.run
def evaluate_robot(task="RidgedTerrainTask") -> float:
  """Returns the best reward managed by the robot design. Done via calling the robogrammar API
  """
  # Type checking
  robo_design = robot()
  
  if not isinstance(robo_design, list) or not all([isinstance(x, int) for x in robo_design]):
      return 0
  
  # Detect if running in Docker and use appropriate host
  url = "http://host.docker.internal:5555/simulate"  # macOS/Windows bridge
  payload = {
      "task": task,
      "grammar_file": "data/designs/grammar_apr30.dot",
      "rule_sequence": robo_design,
      "jobs": 8,
      "optim": True,
      "episodes": 1, # using multiple episodes causes FCValueEstimator to crash apparently --- keep at 1
      "episode_len": 30
   }
  response = requests.post(url, json=payload)
  data = response.json()
  optimization_result = data["distance_travelled"]
  return optimization_result

@funsearch.evolve
def robot() -> List[int]:
  """Returns a list of numbers between 1 and 19 (inclusive) that represent the robot design.
  """
  design = [0]
  
  return design