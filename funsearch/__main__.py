import json
import logging
logging.getLogger("httpx").disabled = True
import os
import pathlib
import pickle
import time

import click
import llm
# import ollama
from dotenv import load_dotenv
# import debugpy

# # Allow other machines to attach to debugpy at port 5678
# debugpy.listen(("0.0.0.0", 5678))
# print("Waiting for debugger attach...")
# debugpy.wait_for_client()  # Pause the program until a debugger attaches
# print("Debugger attached. Continuing execution.")


from funsearch import config, core, sandbox, sampler, programs_database, code_manipulation, evaluator
from funsearch.funsearch_config import FunSearchConfig
from funsearch.metrics_tracker import MetricsTracker
from funsearch.model_checker import verify_model_and_exit_on_error, list_available_models

LOGLEVEL = os.environ.get('LOGLEVEL', 'INFO').upper()
logging.basicConfig(level=LOGLEVEL)


def get_all_subclasses(cls):
  all_subclasses = []

  for subclass in cls.__subclasses__():
    all_subclasses.append(subclass)
    all_subclasses.extend(get_all_subclasses(subclass))

  return all_subclasses


SANDBOX_TYPES = get_all_subclasses(sandbox.DummySandbox) + [sandbox.DummySandbox]
SANDBOX_NAMES = [c.__name__ for c in SANDBOX_TYPES]


def parse_input(filename_or_data: str):
  if len(filename_or_data) == 0:
    raise Exception("No input data specified")
  p = pathlib.Path(filename_or_data)
  if p.exists():
    if p.name.endswith(".json"):
      return json.load(open(filename_or_data, "r"))
    if p.name.endswith(".pickle"):
      return pickle.load(open(filename_or_data, "rb"))
    raise Exception("Unknown file format or filename")
  if "," not in filename_or_data:
    data = [filename_or_data]
  else:
    data = filename_or_data.split(",")
  if data[0].isnumeric():
    f = int if data[0].isdecimal() else float
    data = [f(v) for v in data]
  return data

@click.group()
@click.pass_context
def main(ctx):
  pass


@main.command()
@click.argument("spec_file", type=click.File("r"))
@click.argument('inputs')
# @click.option('--model_name', default="gpt-3.5-turbo-instruct", help='LLM model')
# @click.option('--model_name', default="deepseek-coder", help='LLM model')
<<<<<<< Updated upstream
@click.option('--model_name', default="starcoder2-control", help='LLM model')
=======
@click.option('--config_file', default=None, type=click.File("r"), help='JSON configuration file')
@click.option('--model_name', default="gpt-oss:20b", help='LLM model')
>>>>>>> Stashed changes
@click.option('--output_path', default="./data/", type=click.Path(file_okay=False), help='path for logs and data')
@click.option('--load_backup', default=None, type=click.File("rb"), help='Use existing program database')
@click.option('--iterations', default=-1, type=click.INT, help='Max iterations per sampler')
@click.option('--samplers', default=15, type=click.INT, help='Samplers')
@click.option('--timeout', default=30, type=click.INT, help='Timeout in seconds')
@click.option('--sandbox_type', default="ContainerSandbox", type=click.Choice(SANDBOX_NAMES), help='Sandbox type')
@click.option('--ollama_host', default="localhost", help='Ollama server hostname')
@click.option('--ollama_port', default=11434, type=click.INT, help='Ollama server port')
@click.option('--enable_plots', is_flag=True, help='Generate visualization plots')
def run(spec_file, inputs, config_file, model_name, output_path, load_backup, iterations, samplers, timeout, sandbox_type, ollama_host, ollama_port, enable_plots):
  """ Execute function-search algorithm:

\b
  SPEC_FILE is a python module that provides the basis of the LLM prompt as
            well as the evaluation metric.
            See examples/cap_set_spec.py for an example.\n
\b
  INPUTS    input filename ending in .json or .pickle, or a comma-separated
            input data. The files are expected contain a list with at least
            one element. Elements shall be **passed to the solve() method**
            one by one. Examples
              8
              8,9,10
              ./examples/cap_set_input_data.json
            [carlo] in the cap set case it is an int representing the 
              dimension of the space where we are looking for a cap set
"""

  # Load environment variables from .env file.
  #
  # Using OpenAI APIs with 'llm' package requires setting the variable
  # OPENAI_API_KEY=sk-...
  # See 'llm' package on how to use other providers.
  load_dotenv()

  # Create configuration
  specification = spec_file.read()
  
  # Load config from file if provided, otherwise use CLI args
  if config_file:
    import json
    config_dict = json.load(config_file)
    funsearch_config = FunSearchConfig(**config_dict)
  else:
    funsearch_config = FunSearchConfig(
      model_name=model_name,
      timeout_seconds=timeout,
      max_iterations=iterations,
      num_samplers=samplers,
      output_path=output_path,
      sandbox_type=sandbox_type,
      ollama_host=ollama_host,
      ollama_port=ollama_port
    )
  
  # Auto-configure patterns from specification
  funsearch_config.auto_configure_from_spec(specification)
  
  # Check model availability before proceeding
  verify_model_and_exit_on_error(
    funsearch_config.model_name, 
    funsearch_config.ollama_host, 
    funsearch_config.ollama_port
  )
  
  # Setup logging and metrics
  timestamp = str(int(time.time()))
  log_path = pathlib.Path(funsearch_config.output_path) / timestamp
  if not log_path.exists():
    log_path.mkdir(parents=True)
    logging.info(f"Writing logs to {log_path}")
<<<<<<< Updated upstream

  model = llm.get_model(model_name)
  # model.key = model.get_key()
  lm = sampler.LLM(2, model, log_path)

  specification = spec_file.read()
=======
  
  metrics_tracker = MetricsTracker(timestamp, log_path)
  
  # Configure Ollama host for llm package
  import os
  os.environ['OLLAMA_HOST'] = f"{funsearch_config.ollama_host}:{funsearch_config.ollama_port}"
  
  # Use model name directly
  model = llm.get_model(funsearch_config.model_name)
  lm = sampler.LLM(funsearch_config.samples_per_prompt, model, log_path, metrics_tracker)

>>>>>>> Stashed changes
  function_to_evolve, function_to_run = core._extract_function_names(specification)
  template = code_manipulation.text_to_program(specification)

  conf = config.Config(num_evaluators=1)
  database = programs_database.ProgramsDatabase(
    conf.programs_database, template, function_to_evolve, identifier=timestamp, log_path=log_path)
  if load_backup:
    database.load(load_backup)

  inputs = parse_input(inputs)

  sandbox_class = next(c for c in SANDBOX_TYPES if c.__name__ == sandbox_type)
  evaluators = [evaluator.Evaluator(
    database,
    sandbox_class(base_path=log_path),
    template,
    function_to_evolve,
    function_to_run,
    inputs,
<<<<<<< Updated upstream
  ) for _ in range(conf.num_evaluators)]
=======
    funsearch_config.method_str,
    funsearch_config.method_matcher,
    funsearch_config.method_name_matcher,
    funsearch_config.timeout_seconds,
    metrics_tracker
  ) for _ in range(funsearch_config.num_evaluators)]
>>>>>>> Stashed changes

  # We send the initial implementation to be analysed by one of the evaluators.
  initial = template.get_function(function_to_evolve).body
  evaluators[0].analyse(initial, island_id=None, version_generated=None)
  assert len(database._islands[0]._clusters) > 0, ("Initial analysis failed. Make sure that Sandbox works! "
                                                   "See e.g. the error files under sandbox data.")

  samplers_list = [sampler.Sampler(database, evaluators, lm)
                   for _ in range(funsearch_config.num_samplers)]

  try:
    core.run(samplers_list, database, funsearch_config.max_iterations)
  finally:
    # Save metrics and generate plots
    metrics_tracker.save_metrics()
    metrics_tracker.print_summary()
    if enable_plots:
      metrics_tracker.generate_plots()


@main.command()
@click.argument("db_file", type=click.File("rb"))
def ls(db_file):
  """List programs from a stored database (usually in data/backups/ )"""
  conf = config.Config(num_evaluators=1)

  # A bit silly way to list programs. This probably does not work if config has changed any way
  database = programs_database.ProgramsDatabase(
    conf.programs_database, None, "", identifier="")
  database.load(db_file)

  progs = database.get_best_programs_per_island()
  print("Found {len(progs)} programs")
  for i, (prog, score) in enumerate(progs):
    print(f"{i}: Program with score {score}")
    print(prog)
    print("\n")


@main.command()
@click.option('--model_name', default=None, help='Check specific model (optional)')
@click.option('--ollama_host', default="localhost", help='Ollama server hostname')
@click.option('--ollama_port', default=11434, type=click.INT, help='Ollama server port')
def check_models(model_name, ollama_host, ollama_port):
  """Check Ollama model availability"""
  if model_name:
    print(f"🔍 Checking specific model: {model_name}")
    verify_model_and_exit_on_error(model_name, ollama_host, ollama_port)
  else:
    print("🔍 Listing all available models:")
    list_available_models(ollama_host, ollama_port)


if __name__ == '__main__':
  main()
