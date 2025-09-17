"""Comprehensive metrics tracking and logging system for FunSearch experiments."""

import json
import time
import logging
import hashlib
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple, Union
from dataclasses import dataclass, asdict, field
from collections import defaultdict, deque
try:
    import matplotlib.pyplot as plt
    import numpy as np
    PLOTTING_AVAILABLE = True
except ImportError:
    PLOTTING_AVAILABLE = False


@dataclass
class ProgramRecord:
    """Tracks a specific program and its execution results."""
    program_hash: str
    program_snippet: str  # Condensed version for logging
    full_program_stored: bool  # Whether full program is stored
    timestamp: float
    version_info: Optional[str] = None
    parent_hash: Optional[str] = None  # Hash of program this was based on
    robot_design: Optional[List[int]] = None  # Extracted rule sequence
    scores: List[float] = field(default_factory=list)
    island_id: Optional[int] = None
    execution_count: int = 0
    avg_score: float = 0.0
    best_score: float = float('-inf')


@dataclass
class ExperimentMetrics:
    """Tracks comprehensive metrics for a FunSearch experiment."""
    
    # Basic experiment info
    experiment_id: str
    start_time: float
    
    # Program generation metrics
    programs_generated: int = 0
    programs_syntax_valid: int = 0
    programs_executed: int = 0
    programs_successful: int = 0
    programs_registered: int = 0
    
    # LLM interaction metrics
    llm_calls: int = 0
    llm_total_tokens: int = 0
    llm_avg_response_time: float = 0.0
    llm_response_times: List[float] = field(default_factory=list)
    
    # Error tracking
    syntax_errors: int = 0
    runtime_errors: int = 0
    timeout_errors: int = 0
    
    # Performance metrics
    best_scores: List[float] = field(default_factory=list)
    avg_scores: List[float] = field(default_factory=list)
    score_history: List[Tuple[float, float]] = field(default_factory=list)  # (timestamp, score)
    
    # Island-specific metrics
    island_metrics: Dict[int, Dict[str, Any]] = field(default_factory=dict)
    
    # Evolution metrics
    function_versions: Dict[str, int] = field(default_factory=dict)
    successful_mutations: int = 0
    
    # Program tracking
    program_records: Dict[str, ProgramRecord] = field(default_factory=dict)
    robot_designs: Dict[str, List[int]] = field(default_factory=dict)  # hash -> design
    top_programs: List[Tuple[str, float]] = field(default_factory=list)  # (hash, score) sorted
    
    def __post_init__(self):
        """Initialize derived fields."""
        if not hasattr(self, '_recent_scores'):
            self._recent_scores = deque(maxlen=100)  # Keep last 100 scores for moving average


class MetricsTracker:
    """Centralized metrics tracking and logging system."""
    
    def __init__(self, experiment_id: str, log_path: Path):
        self.metrics = ExperimentMetrics(
            experiment_id=experiment_id,
            start_time=time.time()
        )
        self.log_path = log_path
        self.metrics_file = log_path / "experiment_metrics.json"
        self.plots_dir = log_path / "plots"
        self.plots_dir.mkdir(exist_ok=True)
        
        # Setup logging
        self.logger = logging.getLogger(f"metrics.{experiment_id}")
        handler = logging.FileHandler(log_path / "metrics.log")
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        self.logger.setLevel(logging.INFO)
        
        # Program storage files
        self.programs_archive = log_path / "programs_archive.json"
        self.program_details_log = log_path / "program_details.log"
        self._spec_logged = False  # Track if we've logged the spec once
        
        # Setup detailed program logger
        self.program_logger = logging.getLogger(f"programs.{experiment_id}")
        prog_handler = logging.FileHandler(self.program_details_log)
        prog_formatter = logging.Formatter('%(asctime)s - PROGRAM - %(message)s')
        prog_handler.setFormatter(prog_formatter)
        self.program_logger.addHandler(prog_handler)
        self.program_logger.setLevel(logging.INFO)
        
        self.logger.info(f"Started experiment {experiment_id}")
    
    def _hash_program(self, program_text: str) -> str:
        """Generate SHA256 hash of program content."""
        # Clean the program text for consistent hashing
        cleaned = re.sub(r'\s+', ' ', program_text.strip())
        return hashlib.sha256(cleaned.encode('utf-8')).hexdigest()[:12]
    
    def _extract_evolved_function(self, program_text: str) -> str:
        """Extract just the evolved function(s) from the full program text."""
        lines = program_text.strip().split('\n')

        # Find lines that contain versioned functions (e.g., robot_v1, policy_v2)
        evolved_lines = []
        in_evolved_function = False
        function_indent = 0

        for i, line in enumerate(lines):
            # Check if this line starts a versioned function
            if 'def ' in line and ('_v' in line and any(c.isdigit() for c in line)):
                in_evolved_function = True
                function_indent = len(line) - len(line.lstrip())
                evolved_lines.append(line)
            elif in_evolved_function:
                # Check if we're still in the function
                current_indent = len(line) - len(line.lstrip())
                if line.strip() == "":
                    # Empty line, continue
                    evolved_lines.append(line)
                elif current_indent <= function_indent and line.strip():
                    # We've reached the end of the function
                    break
                else:
                    # Still in the function
                    evolved_lines.append(line)

        return '\n'.join(evolved_lines) if evolved_lines else program_text

    def _create_program_snippet(self, program_text: str, max_lines: int = 20) -> str:
        """Create a condensed snippet of the program for logging."""
        lines = program_text.strip().split('\n')
        
        # Find function definition lines
        func_lines = [i for i, line in enumerate(lines) if 'def ' in line]
        key_lines = [i for i, line in enumerate(lines) if 'return' in line]
        
        # Include function signatures and key lines
        important_indices = set()
        for idx in func_lines[:2]:  # First 2 function definitions
            important_indices.add(idx)
            if idx + 1 < len(lines):  # Include line after def
                important_indices.add(idx + 1)
        
        for idx in key_lines[-2:]:  # Last 2 return statements
            important_indices.add(idx)
        
        # Always include first and last few lines
        for i in range(min(2, len(lines))):
            important_indices.add(i)
        for i in range(max(0, len(lines) - 2), len(lines)):
            important_indices.add(i)
        
        # Sort and create snippet
        indices = sorted(important_indices)[:max_lines]
        snippet_lines = []
        prev_idx = -1
        
        for idx in indices:
            if idx > prev_idx + 1:
                snippet_lines.append("...")
            snippet_lines.append(f"{idx+1:2d}: {lines[idx]}")
            prev_idx = idx
        
        return '\n'.join(snippet_lines)
    
    def _extract_robot_design(self, program_output: Any) -> Optional[List[int]]:
        """Extract robot rule sequence from program output or execution."""
        try:
            # Handle different output types
            if isinstance(program_output, list):
                return [int(x) for x in program_output if isinstance(x, (int, float)) and -1 <= x <= 20]
            elif isinstance(program_output, str):
                # Try to extract numbers from string representation
                numbers = re.findall(r'-?\d+', program_output)
                return [int(n) for n in numbers if -1 <= int(n) <= 20]
            elif isinstance(program_output, (int, float)):
                # Single robot rule (for program-based search)
                rule = int(program_output)
                if -1 <= rule <= 20:
                    return [rule]
        except:
            pass
        return None
    
    def log_program_generated(self, sample: str):
        """Log that a new program was generated by LLM."""
        self.metrics.programs_generated += 1
        self.logger.debug(f"Program generated (total: {self.metrics.programs_generated})")
    
    def log_program_syntax_valid(self, sample: str):
        """Log that a program passed syntax validation."""
        self.metrics.programs_syntax_valid += 1
        self.logger.debug(f"Program syntax valid (total: {self.metrics.programs_syntax_valid})")
    
    def log_program_executed(self, sample: str, execution_time: float):
        """Log that a program was executed successfully."""
        self.metrics.programs_executed += 1
        self.logger.debug(f"Program executed in {execution_time:.3f}s (total: {self.metrics.programs_executed})")
    
    def log_program_successful(self, sample: str, score: float, island_id: Optional[int] = None, 
                             program_text: Optional[str] = None, robot_output: Optional[Any] = None):
        """Log that a program ran successfully and produced a score."""
        self.metrics.programs_successful += 1
        self.metrics._recent_scores.append(score)
        
        # Update score history
        timestamp = time.time() - self.metrics.start_time
        self.metrics.score_history.append((timestamp, score))
        
        # Process and store program information
        if program_text:
            program_hash = self._hash_program(program_text)
            program_snippet = self._create_program_snippet(program_text)
            robot_design = self._extract_robot_design(robot_output) if robot_output else None
            
            # Update or create program record
            if program_hash not in self.metrics.program_records:
                self.metrics.program_records[program_hash] = ProgramRecord(
                    program_hash=program_hash,
                    program_snippet=program_snippet,
                    full_program_stored=False,  # Will be stored in archive
                    timestamp=timestamp,
                    robot_design=robot_design,
                    island_id=island_id
                )
                
                # Store full program in archive
                self._store_full_program(program_hash, program_text)
                
            # Update program record with new score
            record = self.metrics.program_records[program_hash]
            record.scores.append(score)
            record.execution_count += 1
            record.avg_score = sum(record.scores) / len(record.scores)
            record.best_score = max(record.scores)
            
            if robot_design:
                self.metrics.robot_designs[program_hash] = robot_design
            
            # Log detailed program information
            self.program_logger.info(f"SCORE: {score:.4f} | HASH: {program_hash} | ISLAND: {island_id or 'N/A'}")
            if robot_design:
                self.program_logger.info(f"ROBOT: {robot_design}")
            self.program_logger.info(f"SNIPPET:\n{program_snippet}")

            # Log the full spec once in program_details, then only evolved function
            if not self._spec_logged:
                self.program_logger.info(f"FULL_SPEC:\n{program_text}")
                self._spec_logged = True
            else:
                # Only log the evolved function part
                evolved_function = self._extract_evolved_function(program_text)
                self.program_logger.info(f"EVOLVED_FUNCTION:\n{evolved_function}")
            
            # Update top programs list
            self._update_top_programs(program_hash, score)
        
        # Update best and average scores
        if not self.metrics.best_scores or score > max(self.metrics.best_scores):
            self.metrics.best_scores.append(score)
            self.logger.info(f"🏆 NEW BEST SCORE: {score:.4f}")
            if program_text:
                self.logger.info(f"   Program Hash: {program_hash}")
                if robot_design:
                    self.logger.info(f"   Robot Design: {robot_design}")
        
        # Update moving average
        if len(self.metrics._recent_scores) >= 10:
            avg_score = sum(self.metrics._recent_scores) / len(self.metrics._recent_scores)
            self.metrics.avg_scores.append(avg_score)
        
        # Island-specific tracking
        if island_id is not None:
            if island_id not in self.metrics.island_metrics:
                self.metrics.island_metrics[island_id] = {}
            if 'scores' not in self.metrics.island_metrics[island_id]:
                self.metrics.island_metrics[island_id]['scores'] = []
            self.metrics.island_metrics[island_id]['scores'].append(score)
            self.metrics.island_metrics[island_id]['last_update'] = timestamp
    
    def _store_full_program(self, program_hash: str, program_text: str):
        """Store full program text in the archive file."""
        try:
            # Load existing archive or create new one
            archive = {}
            if self.programs_archive.exists():
                with open(self.programs_archive, 'r') as f:
                    archive = json.load(f)
            
            # Add program to archive
            archive[program_hash] = {
                'timestamp': time.time(),
                'program_text': program_text
            }
            
            # Save updated archive
            with open(self.programs_archive, 'w') as f:
                json.dump(archive, f, indent=2)
                
            # Mark as stored
            if program_hash in self.metrics.program_records:
                self.metrics.program_records[program_hash].full_program_stored = True
                
        except Exception as e:
            self.logger.warning(f"Failed to store program {program_hash}: {e}")
    
    def _update_top_programs(self, program_hash: str, score: float):
        """Update the list of top-performing programs."""
        # Add to top programs list
        self.metrics.top_programs.append((program_hash, score))
        
        # Sort by score (descending) and keep top 20
        self.metrics.top_programs.sort(key=lambda x: x[1], reverse=True)
        self.metrics.top_programs = self.metrics.top_programs[:20]
    
    def get_program_details(self, program_hash: str) -> Optional[str]:
        """Retrieve full program text from archive."""
        try:
            if not self.programs_archive.exists():
                return None
            
            with open(self.programs_archive, 'r') as f:
                archive = json.load(f)
            
            if program_hash in archive:
                return archive[program_hash]['program_text']
                
        except Exception as e:
            self.logger.warning(f"Failed to retrieve program {program_hash}: {e}")
        return None
    
    def print_top_programs_summary(self, top_n: int = 5):
        """Print a summary of top-performing programs."""
        print(f"\n🏆 TOP {top_n} PROGRAMS:")
        print("=" * 80)
        
        for i, (prog_hash, score) in enumerate(self.metrics.top_programs[:top_n]):
            record = self.metrics.program_records.get(prog_hash)
            if record:
                print(f"{i+1}. Score: {score:.4f} | Hash: {prog_hash} | Executions: {record.execution_count}")
                if record.robot_design:
                    print(f"   Robot Design: {record.robot_design}")
                print(f"   Snippet:\n{record.program_snippet}")
                print("-" * 40)
    
    def print_summary(self):
        """Print a comprehensive experiment summary."""
        duration = time.time() - self.metrics.start_time
        
        print(f"\n📊 FUNSEARCH EXPERIMENT SUMMARY")
        print("=" * 80)
        print(f"⏱️  Duration: {duration/60:.1f} minutes")
        print(f"🧬 Programs Generated: {self.metrics.programs_generated}")
        print(f"✅ Syntax Valid: {self.metrics.programs_syntax_valid} ({100*self.metrics.programs_syntax_valid/max(1,self.metrics.programs_generated):.1f}%)")
        print(f"🔄 Executed: {self.metrics.programs_executed} ({100*self.metrics.programs_executed/max(1,self.metrics.programs_syntax_valid):.1f}%)")
        print(f"🎯 Successful: {self.metrics.programs_successful} ({100*self.metrics.programs_successful/max(1,self.metrics.programs_executed):.1f}%)")
        print(f"📚 Registered: {self.metrics.programs_registered}")
        
        if self.metrics.best_scores:
            print(f"🏆 Best Score: {max(self.metrics.best_scores):.4f}")
        
        if self.metrics._recent_scores:
            avg = sum(self.metrics._recent_scores) / len(self.metrics._recent_scores)
            print(f"📈 Recent Avg: {avg:.4f} (last {len(self.metrics._recent_scores)} scores)")
        
        print(f"❌ Errors: Syntax({self.metrics.syntax_errors}) Runtime({self.metrics.runtime_errors}) Timeout({self.metrics.timeout_errors})")
        print(f"🤖 LLM Calls: {self.metrics.llm_calls}")
        
        # Show unique programs
        unique_programs = len(self.metrics.program_records)
        print(f"🔍 Unique Programs: {unique_programs}")
        
        # Show top programs summary
        if self.metrics.top_programs:
            self.print_top_programs_summary(3)
    
    def log_program_registered(self, island_id: int, function_name: str):
        """Log that a program was registered in the database."""
        self.metrics.programs_registered += 1
        
        # Track function versions
        if function_name not in self.metrics.function_versions:
            self.metrics.function_versions[function_name] = 0
        self.metrics.function_versions[function_name] += 1
        
        # Track successful mutations
        if self.metrics.function_versions[function_name] > 1:
            self.metrics.successful_mutations += 1
        
        self.logger.info(f"Program registered in island {island_id}: {function_name}")
    
    def log_llm_call(self, prompt_length: int, response_length: int, response_time: float):
        """Log LLM API call metrics."""
        self.metrics.llm_calls += 1
        self.metrics.llm_total_tokens += prompt_length + response_length
        self.metrics.llm_response_times.append(response_time)
        
        # Update average response time
        self.metrics.llm_avg_response_time = sum(self.metrics.llm_response_times) / len(self.metrics.llm_response_times)
        
        self.logger.debug(f"LLM call {self.metrics.llm_calls}: {response_time:.3f}s, {response_length} tokens")
    
    def log_error(self, error_type: str, error_msg: str, sample: str = ""):
        """Log different types of errors."""
        if error_type == "syntax":
            self.metrics.syntax_errors += 1
        elif error_type == "runtime":
            self.metrics.runtime_errors += 1
        elif error_type == "timeout":
            self.metrics.timeout_errors += 1
        
        self.logger.warning(f"{error_type.capitalize()} error: {error_msg}")
        if sample:
            # Handle different sample types safely
            if hasattr(sample, 'text'):  # Response object
                sample_text = str(sample.text)[:200]
            elif isinstance(sample, str):
                sample_text = sample[:200]
            else:
                sample_text = str(sample)[:200]
            self.logger.debug(f"Failed sample: {sample_text}...")
    
    def save_metrics(self):
        """Save current metrics to JSON file."""
        # Convert to serializable format
        metrics_dict = asdict(self.metrics)
        
        # Handle non-serializable fields
        metrics_dict['llm_response_times'] = self.metrics.llm_response_times
        
        with open(self.metrics_file, 'w') as f:
            json.dump(metrics_dict, f, indent=2)
    
    def generate_plots(self):
        """Generate comprehensive visualization plots."""
        if not PLOTTING_AVAILABLE:
            self.logger.warning("Matplotlib not available. Skipping plot generation.")
            return
            
        try:
            self._plot_score_evolution()
            self._plot_success_rates()
            self._plot_error_breakdown()
            self._plot_llm_metrics()
            self._plot_island_performance()
            self.logger.info("Generated all visualization plots")
        except Exception as e:
            self.logger.error(f"Failed to generate plots: {e}")
    
    def _plot_score_evolution(self):
        """Plot score evolution over time."""
        if not self.metrics.score_history:
            return
        
        timestamps, scores = zip(*self.metrics.score_history)
        
        plt.figure(figsize=(12, 8))
        
        # Plot all scores
        plt.subplot(2, 2, 1)
        plt.scatter(timestamps, scores, alpha=0.6, s=20)
        plt.xlabel('Time (seconds)')
        plt.ylabel('Score')
        plt.title('Score Evolution Over Time')
        plt.grid(True, alpha=0.3)
        
        # Plot best scores
        plt.subplot(2, 2, 2)
        if self.metrics.best_scores:
            plt.plot(range(len(self.metrics.best_scores)), self.metrics.best_scores, 'g-', linewidth=2)
            plt.xlabel('Best Score Updates')
            plt.ylabel('Best Score')
            plt.title('Best Score Progress')
            plt.grid(True, alpha=0.3)
        
        # Plot moving average
        plt.subplot(2, 2, 3)
        if self.metrics.avg_scores:
            plt.plot(range(len(self.metrics.avg_scores)), self.metrics.avg_scores, 'b-', linewidth=2)
            plt.xlabel('Evaluation Windows')
            plt.ylabel('Average Score')
            plt.title('Moving Average Score')
            plt.grid(True, alpha=0.3)
        
        # Plot score distribution
        plt.subplot(2, 2, 4)
        if scores:
            plt.hist(scores, bins=30, alpha=0.7, edgecolor='black')
            plt.xlabel('Score')
            plt.ylabel('Frequency')
            plt.title('Score Distribution')
            plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / 'score_evolution.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_success_rates(self):
        """Plot program success rates."""
        plt.figure(figsize=(10, 6))
        
        categories = ['Generated', 'Syntax Valid', 'Executed', 'Successful', 'Registered']
        values = [
            self.metrics.programs_generated,
            self.metrics.programs_syntax_valid,
            self.metrics.programs_executed,
            self.metrics.programs_successful,
            self.metrics.programs_registered
        ]
        
        bars = plt.bar(categories, values, color=['skyblue', 'lightgreen', 'orange', 'gold', 'lightcoral'])
        
        # Add percentage labels
        for i, (bar, value) in enumerate(zip(bars, values)):
            if i > 0 and values[0] > 0:
                percentage = (value / values[0]) * 100
                plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(values)*0.01,
                        f'{percentage:.1f}%', ha='center', va='bottom')
        
        plt.ylabel('Count')
        plt.title('Program Processing Pipeline Success Rates')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / 'success_rates.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_error_breakdown(self):
        """Plot breakdown of different error types."""
        error_types = ['Syntax Errors', 'Runtime Errors', 'Timeout Errors']
        error_counts = [self.metrics.syntax_errors, self.metrics.runtime_errors, self.metrics.timeout_errors]
        
        if sum(error_counts) == 0:
            return
        
        plt.figure(figsize=(8, 6))
        colors = ['red', 'orange', 'purple']
        wedges, texts, autotexts = plt.pie(error_counts, labels=error_types, colors=colors, 
                                          autopct='%1.1f%%', startangle=90)
        plt.title('Error Type Breakdown')
        plt.axis('equal')
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / 'error_breakdown.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_llm_metrics(self):
        """Plot LLM performance metrics."""
        if not self.metrics.llm_response_times:
            return
        
        plt.figure(figsize=(12, 8))
        
        # Response time evolution
        plt.subplot(2, 2, 1)
        plt.plot(range(len(self.metrics.llm_response_times)), self.metrics.llm_response_times, 'b-', alpha=0.7)
        plt.xlabel('LLM Call')
        plt.ylabel('Response Time (s)')
        plt.title('LLM Response Time Evolution')
        plt.grid(True, alpha=0.3)
        
        # Response time distribution
        plt.subplot(2, 2, 2)
        plt.hist(self.metrics.llm_response_times, bins=20, alpha=0.7, edgecolor='black')
        plt.xlabel('Response Time (s)')
        plt.ylabel('Frequency')
        plt.title('LLM Response Time Distribution')
        plt.grid(True, alpha=0.3)
        
        # Cumulative metrics
        plt.subplot(2, 2, 3)
        cumulative_calls = list(range(1, len(self.metrics.llm_response_times) + 1))
        plt.plot(cumulative_calls, cumulative_calls, 'g-', linewidth=2)
        plt.xlabel('Time')
        plt.ylabel('Cumulative LLM Calls')
        plt.title('Cumulative LLM Usage')
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / 'llm_metrics.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def _plot_island_performance(self):
        """Plot performance comparison across islands."""
        if not self.metrics.island_metrics:
            return
        
        plt.figure(figsize=(12, 6))
        
        island_ids = list(self.metrics.island_metrics.keys())
        island_best_scores = []
        island_avg_scores = []
        
        for island_id in island_ids:
            scores = self.metrics.island_metrics[island_id].get('scores', [])
            if scores:
                island_best_scores.append(max(scores))
                island_avg_scores.append(sum(scores) / len(scores))
            else:
                island_best_scores.append(0)
                island_avg_scores.append(0)
        
        x = np.arange(len(island_ids))
        width = 0.35
        
        plt.bar(x - width/2, island_best_scores, width, label='Best Score', alpha=0.8)
        plt.bar(x + width/2, island_avg_scores, width, label='Average Score', alpha=0.8)
        
        plt.xlabel('Island ID')
        plt.ylabel('Score')
        plt.title('Performance Comparison Across Islands')
        plt.xticks(x, island_ids)
        plt.legend()
        plt.grid(True, alpha=0.3, axis='y')
        
        plt.tight_layout()
        plt.savefig(self.plots_dir / 'island_performance.png', dpi=300, bbox_inches='tight')
        plt.close()
    
    def print_summary(self):
        """Print a comprehensive summary of experiment metrics."""
        runtime = time.time() - self.metrics.start_time
        
        print("\n" + "="*60)
        print(f"EXPERIMENT SUMMARY: {self.metrics.experiment_id}")
        print("="*60)
        print(f"Runtime: {runtime/60:.2f} minutes")
        print(f"Programs generated: {self.metrics.programs_generated}")
        print(f"Syntax valid: {self.metrics.programs_syntax_valid} ({self.metrics.programs_syntax_valid/max(1,self.metrics.programs_generated)*100:.1f}%)")
        print(f"Successfully executed: {self.metrics.programs_executed} ({self.metrics.programs_executed/max(1,self.metrics.programs_generated)*100:.1f}%)")
        print(f"Successful (scored): {self.metrics.programs_successful} ({self.metrics.programs_successful/max(1,self.metrics.programs_generated)*100:.1f}%)")
        print(f"Registered in DB: {self.metrics.programs_registered}")
        
        print(f"\nLLM Metrics:")
        print(f"Total calls: {self.metrics.llm_calls}")
        print(f"Average response time: {self.metrics.llm_avg_response_time:.3f}s")
        print(f"Total tokens: {self.metrics.llm_total_tokens}")
        
        print(f"\nErrors:")
        print(f"Syntax errors: {self.metrics.syntax_errors}")
        print(f"Runtime errors: {self.metrics.runtime_errors}")
        print(f"Timeout errors: {self.metrics.timeout_errors}")
        
        if self.metrics.best_scores:
            print(f"\nBest score achieved: {max(self.metrics.best_scores):.4f}")
        if self.metrics.avg_scores:
            print(f"Final average score: {self.metrics.avg_scores[-1]:.4f}")
        
        print(f"\nActive islands: {len(self.metrics.island_metrics)}")
        print(f"Successful mutations: {self.metrics.successful_mutations}")
        print("="*60)