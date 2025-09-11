#!/usr/bin/env python3
"""Test script specifically for metrics tracker without matplotlib dependency."""

import tempfile
import sys
from pathlib import Path

# Add funsearch to path
sys.path.insert(0, str(Path(__file__).parent / "funsearch"))

def test_metrics_tracker_core():
    """Test the core metrics tracking functionality without matplotlib."""
    print("Testing metrics tracker core functionality...")
    
    try:
        # Import without matplotlib dependencies
        import sys
        # Temporarily mock matplotlib to avoid import error
        class MockMatplotlib:
            def __getattr__(self, name):
                return MockMatplotlib()
            def __call__(self, *args, **kwargs):
                return MockMatplotlib()
        
        sys.modules['matplotlib'] = MockMatplotlib()
        sys.modules['matplotlib.pyplot'] = MockMatplotlib()
        sys.modules['numpy'] = MockMatplotlib()
        
        from funsearch.metrics_tracker import MetricsTracker, ExperimentMetrics
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Test ExperimentMetrics dataclass creation
            metrics = ExperimentMetrics("test_exp", 1234567890.0)
            print("✅ ExperimentMetrics dataclass created successfully")
            
            # Test MetricsTracker creation
            tracker = MetricsTracker("test_experiment", temp_path)
            print("✅ MetricsTracker created successfully")
            
            # Test basic logging methods
            tracker.log_program_generated("def test(): pass")
            tracker.log_program_syntax_valid("def test(): pass")
            tracker.log_program_executed("def test(): pass", 0.1)
            tracker.log_program_successful("def test(): pass", 0.5)
            tracker.log_llm_call(100, 50, 0.5)
            tracker.log_error("syntax", "Test error")
            
            # Test island-specific logging
            tracker.log_program_successful("def test2(): pass", 0.7, island_id=1)
            tracker.log_program_registered(1, "test_function_v1")
            
            print("✅ All logging methods work correctly")
            
            # Verify metrics were recorded
            assert tracker.metrics.programs_generated == 1
            assert tracker.metrics.programs_syntax_valid == 1
            assert tracker.metrics.programs_executed == 1
            assert tracker.metrics.programs_successful == 2  # Two successful calls
            assert tracker.metrics.llm_calls == 1
            assert tracker.metrics.syntax_errors == 1
            assert tracker.metrics.programs_registered == 1
            
            print("✅ Metrics counting is correct")
            print(f"   Programs generated: {tracker.metrics.programs_generated}")
            print(f"   Programs successful: {tracker.metrics.programs_successful}")
            print(f"   LLM calls: {tracker.metrics.llm_calls}")
            print(f"   Syntax errors: {tracker.metrics.syntax_errors}")
            print(f"   Programs registered: {tracker.metrics.programs_registered}")
            
            # Test island metrics
            assert 1 in tracker.metrics.island_metrics
            assert len(tracker.metrics.island_metrics[1]['scores']) == 1
            assert tracker.metrics.island_metrics[1]['scores'][0] == 0.7
            
            print("✅ Island-specific metrics work correctly")
            
            # Test function version tracking
            assert 'test_function_v1' in tracker.metrics.function_versions
            assert tracker.metrics.function_versions['test_function_v1'] == 1
            
            print("✅ Function version tracking works correctly")
            
            # Test metrics saving
            tracker.save_metrics()
            metrics_file = temp_path / "experiment_metrics.json"
            assert metrics_file.exists(), "Metrics file should be created"
            
            print("✅ Metrics saving works correctly")
            
            # Test summary printing (should not crash)
            tracker.print_summary()
            print("✅ Summary printing works correctly")
            
        return True
        
    except Exception as e:
        print(f"❌ Metrics tracker test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run the metrics test."""
    print("🔧 Testing Metrics Tracker Core Functionality")
    print("=" * 50)
    
    success = test_metrics_tracker_core()
    
    print("\n" + "=" * 50)
    if success:
        print("✅ Metrics tracker core functionality test passed!")
        return True
    else:
        print("❌ Metrics tracker test failed.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)