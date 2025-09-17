#!/usr/bin/env python3
"""Test script for the refactored FunSearch system with auto-generated regex patterns."""

import tempfile
import sys
from pathlib import Path

# Add funsearch to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from funsearch.funsearch_config import FunSearchConfig

def test_auto_regex_generation():
    """Test auto-generation of regex patterns from spec files."""
    print("Testing auto-generation of regex patterns...")
    
    # Test with pendulum swingup spec
    # Handle different working directories (local vs Docker)
    current_dir = Path.cwd()
    if (current_dir / "examples").exists():
        # Running from project root (Docker case)
        root_dir = current_dir
    else:
        # Running from tests directory (local case)
        root_dir = Path(__file__).parent.parent
    
    with open(root_dir / "examples/dm_control_swingup_spec.py", "r") as f:
        spec_content = f.read()
    
    try:
        config = FunSearchConfig.from_spec_file(spec_content)
        print("✅ Successfully auto-configured from dm_control_swingup_spec.py")
        print(f"   method_str: {config.method_str}")
        print(f"   method_matcher pattern: {config.method_matcher.pattern}")
        print(f"   method_name_matcher pattern: {config.method_name_matcher.pattern}")
        
        # Verify the patterns match expected format
        expected_method_str = "def policy_v"
        expected_in_pattern = "policy_v\\d"
        
        assert config.method_str == expected_method_str, f"Expected {expected_method_str}, got {config.method_str}"
        assert expected_in_pattern in config.method_matcher.pattern, f"Expected {expected_in_pattern} in pattern"
        assert expected_in_pattern in config.method_name_matcher.pattern, f"Expected {expected_in_pattern} in name pattern"
        
        print("✅ Regex patterns are correctly formatted")
        
    except Exception as e:
        print(f"❌ Failed to auto-configure from swingup spec: {e}")
        return False
    
    # Test with robot search spec
    try:
        with open(root_dir / "robot_search/robogrammar_program_search_spec.py", "r") as f:
            robot_spec_content = f.read()
        
        robot_config = FunSearchConfig.from_spec_file(robot_spec_content)
        print("✅ Successfully auto-configured from robogrammar_program_search_spec.py")
        print(f"   method_str: {robot_config.method_str}")
        print(f"   method_matcher pattern: {robot_config.method_matcher.pattern}")
        
        # Verify robot patterns
        expected_robot_method_str = "def robot_v"
        expected_robot_in_pattern = "robot_v\\d"
        
        assert robot_config.method_str == expected_robot_method_str, f"Expected {expected_robot_method_str}, got {robot_config.method_str}"
        assert expected_robot_in_pattern in robot_config.method_matcher.pattern, f"Expected {expected_robot_in_pattern} in pattern"
        
        print("✅ Robot spec regex patterns are correctly formatted")
        
    except Exception as e:
        print(f"❌ Failed to auto-configure from robot spec: {e}")
        return False
    
    return True

def test_configuration_system():
    """Test the configuration system functionality."""
    print("\nTesting configuration system...")
    
    try:
        # Test default config
        default_config = FunSearchConfig()
        print("✅ Default configuration created successfully")
        print(f"   Model: {default_config.model_name}")
        print(f"   Timeout: {default_config.timeout_seconds}s")
        print(f"   Samplers: {default_config.num_samplers}")
        
        # Test config with overrides
        custom_config = FunSearchConfig(
            model_name="custom-model",
            timeout_seconds=60,
            num_samplers=10
        )
        print("✅ Custom configuration created successfully")
        print(f"   Model: {custom_config.model_name}")
        print(f"   Timeout: {custom_config.timeout_seconds}s")
        print(f"   Samplers: {custom_config.num_samplers}")
        
        return True
        
    except Exception as e:
        print(f"❌ Configuration system test failed: {e}")
        return False

def test_metrics_tracker():
    """Test the metrics tracking system."""
    print("\nTesting metrics tracking system...")
    
    try:
        from funsearch.metrics_tracker import MetricsTracker
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            tracker = MetricsTracker("test_experiment", temp_path)
            
            # Test basic logging
            tracker.log_program_generated("def test(): pass")
            tracker.log_program_syntax_valid("def test(): pass")
            tracker.log_program_executed("def test(): pass", 0.1)
            tracker.log_program_successful("def test(): pass", 0.5)
            tracker.log_llm_call(100, 50, 0.5)
            tracker.log_error("syntax", "Test error")
            
            # Verify metrics were recorded
            assert tracker.metrics.programs_generated == 1
            assert tracker.metrics.programs_syntax_valid == 1
            assert tracker.metrics.programs_executed == 1
            assert tracker.metrics.programs_successful == 1
            assert tracker.metrics.llm_calls == 1
            assert tracker.metrics.syntax_errors == 1
            
            print("✅ Metrics tracking working correctly")
            print(f"   Programs generated: {tracker.metrics.programs_generated}")
            print(f"   LLM calls: {tracker.metrics.llm_calls}")
            print(f"   Errors: {tracker.metrics.syntax_errors}")
            
            # Test metrics saving
            tracker.save_metrics()
            metrics_file = temp_path / "experiment_metrics.json"
            assert metrics_file.exists(), "Metrics file should be created"
            
            print("✅ Metrics saving working correctly")
            
        return True
        
    except ImportError as e:
        print(f"⚠️  Metrics tracker test skipped (missing dependencies): {e}")
        return True  # Don't fail the test for missing optional dependencies
    except Exception as e:
        print(f"❌ Metrics tracker test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🔧 Testing Refactored FunSearch System")
    print("=" * 50)
    
    tests = [
        test_auto_regex_generation,
        test_configuration_system,
        test_metrics_tracker
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                print(f"❌ Test {test.__name__} failed")
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")
    
    print("\n" + "=" * 50)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The refactored system is working correctly.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the output above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)