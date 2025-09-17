#!/usr/bin/env python3
"""
Simple test of the crash logging functionality without external dependencies.
"""

import tempfile
from pathlib import Path

def test_crash_logging_concept():
    """Test the concept of saving last response on crash."""
    
    class SimpleLLM:
        def __init__(self, log_path):
            self.log_path = log_path
            self.last_prompt = None
            self.last_response = None
            self.last_prompt_count = None
            self.prompt_count = 0
        
        def get_response(self, prompt):
            """Simulate getting a response from LLM."""
            # Different types of responses to test
            responses = [
                "def policy_v1(): return 0.5",  # Normal
                "def policy_v1():\n    return None",  # Problematic  
                {"weird": "object"},  # Very problematic
                None,  # Null response
            ]
            
            response = responses[self.prompt_count % len(responses)]
            
            # Store last response (this is the key part)
            self.last_prompt = prompt
            self.last_response = response
            self.last_prompt_count = self.prompt_count
            
            self.prompt_count += 1
            return response
        
        def save_crash_debug_info(self):
            """Save the last LLM response when system crashes."""
            if self.log_path is not None:  # Allow None responses to be logged
                try:
                    with open(self.log_path / f"CRASH_last_response_{self.last_prompt_count}.log", "w") as f:
                        f.write(f"=== CRASH DEBUG INFO ===\n")
                        f.write(f"RESPONSE TYPE: {type(self.last_response)}\n")
                        f.write(f"RESPONSE REPR: {repr(self.last_response)}\n") 
                        f.write(f"RESPONSE STR: {str(self.last_response)}\n")
                        f.write(f"PROMPT COUNT: {self.last_prompt_count}\n\n")
                        f.write(f"=== PROMPT THAT GENERATED THIS RESPONSE ===\n")
                        f.write(self.last_prompt or "No prompt recorded")
                    return True
                except Exception as e:
                    print(f"Failed to save crash debug info: {e}")
                    return False
            return False
    
    # Run the test
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        llm = SimpleLLM(temp_path)
        
        print("🧪 Testing crash logging functionality...")
        
        # Generate several responses
        for i in range(4):
            prompt = f"def policy(): # Iteration {i}"
            response = llm.get_response(prompt)
            print(f"Response {i}: {type(response)} - {str(response)[:50]}...")
        
        # Simulate a crash and save debug info
        print("\n💥 Simulating crash and saving debug info...")
        success = llm.save_crash_debug_info()
        
        if success:
            print("✅ Crash debug info saved successfully")
            
            # Check the contents
            crash_files = list(temp_path.glob("CRASH_*.log"))
            if crash_files:
                print(f"📄 Crash file: {crash_files[0].name}")
                with open(crash_files[0]) as f:
                    contents = f.read()
                    print("📋 Contents preview:")
                    print("-" * 40)
                    print(contents)
                    print("-" * 40)
                    
                # Verify it contains the expected info
                if "CRASH DEBUG INFO" in contents:
                    print("✅ Crash debug header found")
                if "RESPONSE TYPE:" in contents:
                    print("✅ Response type logged") 
                if f"Iteration {llm.last_prompt_count}" in contents:
                    print("✅ Correct prompt logged")
                    
                print("🎯 Crash logging test PASSED!")
            else:
                print("❌ No crash files found")
        else:
            print("❌ Failed to save crash debug info")

if __name__ == "__main__":
    test_crash_logging_concept()