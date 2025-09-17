#!/usr/bin/env python3
"""
Test script to verify that LLM crash logging works correctly.
This tests just the LLM class functionality without requiring external dependencies.
"""

import tempfile
from pathlib import Path
import sys
import os

# Add funsearch to path
sys.path.insert(0, str(Path(__file__).parent))

# Mock the llm module to avoid dependency issues
class MockLLMModule:
    class Model:
        def prompt(self, prompt):
            return "mock response"

sys.modules['llm'] = MockLLMModule()

from funsearch.sampler import LLM

class MockLLMModel:
    """Mock LLM model that returns problematic responses to test crash logging."""
    
    def __init__(self, response_to_return):
        self.response_to_return = response_to_return
    
    def prompt(self, prompt):
        return self.response_to_return

def test_crash_logging():
    """Test that we can capture the last LLM response when things crash."""
    
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # Test 1: Normal response (should not create crash log)
        print("🧪 Test 1: Normal response handling...")
        normal_model = MockLLMModel("def policy_v1(): return 0.5")
        llm = LLM(samples_per_prompt=1, model=normal_model, log_path=temp_path)
        
        try:
            result = llm._draw_sample("def policy(): ")
            print(f"✅ Normal response handled: {result[:50]}...")
        except Exception as e:
            print(f"❌ Normal response failed: {e}")
        
        # Test 2: Problematic response that might cause downstream crash
        print("\n🧪 Test 2: Problematic response + simulated crash...")
        problematic_model = MockLLMModel("def policy_v1():\n    return None # This returns None instead of float")
        llm2 = LLM(samples_per_prompt=1, model=problematic_model, log_path=temp_path)
        
        # Get the response first
        try:
            result = llm2._draw_sample("def policy(): ")
            print(f"✅ Problematic response captured: {result[:50]}...")
        except Exception as e:
            print(f"❌ Response capture failed: {e}")
        
        # Now simulate a crash and save debug info
        print("💥 Simulating downstream crash...")
        llm2.save_crash_debug_info()
        
        # Check if crash debug file was created
        crash_files = list(temp_path.glob("CRASH_last_response_*.log"))
        if crash_files:
            print(f"✅ Crash debug file created: {crash_files[0].name}")
            
            # Read and display the contents
            with open(crash_files[0]) as f:
                contents = f.read()
                print("📋 Crash debug contents:")
                print("-" * 40)
                print(contents[:500])  # First 500 chars
                print("-" * 40)
        else:
            print("❌ No crash debug file was created")
            
        # Test 3: Very problematic response (non-string object)
        print("\n🧪 Test 3: Non-string response object...")
        
        class WeirdResponse:
            def __init__(self):
                self.data = "This is a weird response object"
            def __str__(self):
                return self.data
            def __repr__(self):
                return f"WeirdResponse('{self.data}')"
        
        weird_model = MockLLMModel(WeirdResponse())
        llm3 = LLM(samples_per_prompt=1, model=weird_model, log_path=temp_path)
        
        try:
            result = llm3._draw_sample("def policy(): ")
            print(f"✅ Weird response handled: {str(result)[:50]}...")
            
            # Simulate crash and save
            llm3.save_crash_debug_info()
            
            # Check for the crash file
            crash_files = list(temp_path.glob("CRASH_last_response_*.log"))
            latest_crash = max(crash_files, key=lambda f: f.stat().st_mtime) if crash_files else None
            
            if latest_crash:
                print(f"✅ Weird response crash debug saved: {latest_crash.name}")
                with open(latest_crash) as f:
                    contents = f.read()
                    if "WeirdResponse" in contents:
                        print("✅ Object type correctly captured in crash log")
                    else:
                        print("⚠️  Object type not found in crash log")
            
        except Exception as e:
            print(f"❌ Weird response test failed: {e}")

    print("\n🎯 Crash logging test completed!")

if __name__ == "__main__":
    test_crash_logging()