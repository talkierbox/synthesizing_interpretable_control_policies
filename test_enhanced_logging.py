#!/usr/bin/env python3
"""Test script for enhanced program-score logging system."""

import tempfile
import time
from pathlib import Path
from funsearch.metrics_tracker import MetricsTracker

def test_enhanced_logging():
    """Test the enhanced logging features."""
    
    # Create temporary directory for testing
    with tempfile.TemporaryDirectory() as temp_dir:
        log_path = Path(temp_dir)
        
        # Create metrics tracker
        tracker = MetricsTracker("test_experiment", log_path)
        
        print("🧪 Testing Enhanced Program-Score Logging System")
        print("=" * 60)
        
        # Test 1: Log some sample programs
        sample_programs = [
            """def robot_v1(input_list):
    if len(input_list) < 3:
        return 1
    return 5""",
            """def robot_v2(input_list):
    if len(input_list) < 5:
        return 2
    return -1""",
            """def robot_v3(input_list):
    import random
    return random.randint(0, 19)"""
        ]
        
        sample_robot_designs = [
            [0, 1, 2, 5],
            [0, 7, 2, 16, -1],
            [0, 12, 3, 18, 9, 8]
        ]
        
        sample_scores = [2.5, 4.7, 1.2, 3.8, 5.1]
        
        print("📝 Logging sample programs...")
        
        for i, (program, robot_design) in enumerate(zip(sample_programs, sample_robot_designs)):
            # Log multiple scores for each program to test aggregation
            for j, score in enumerate(sample_scores[:2]):
                tracker.log_program_successful(
                    sample=f"sample_{i}_{j}",
                    score=score + i * 0.5,  # Vary scores
                    island_id=i % 3,
                    program_text=program,
                    robot_output=robot_design
                )
                print(f"   ✓ Logged program {i+1}, execution {j+1}: score={score + i * 0.5:.1f}")
        
        print("\n📊 Generated Metrics Summary:")
        tracker.print_summary()
        
        print("\n🔍 Testing Program Details Retrieval:")
        for i, hash_score in enumerate(tracker.metrics.top_programs[:2]):
            program_hash, score = hash_score
            full_program = tracker.get_program_details(program_hash)
            record = tracker.metrics.program_records[program_hash]
            
            print(f"\n{i+1}. Program Hash: {program_hash}")
            print(f"   Best Score: {score:.2f}")
            print(f"   Executions: {record.execution_count}")
            print(f"   Robot Design: {record.robot_design}")
            print(f"   Full Program Retrieved: {'✓' if full_program else '✗'}")
            if full_program:
                print(f"   Program Length: {len(full_program)} chars")
        
        print(f"\n📁 Files Created:")
        for file_path in log_path.glob("*"):
            size = file_path.stat().st_size
            print(f"   {file_path.name}: {size} bytes")
        
        print(f"\n✅ Test completed successfully!")
        print(f"   Programs Archive: {tracker.programs_archive.exists()}")
        print(f"   Program Details Log: {tracker.program_details_log.exists()}")
        print(f"   Unique Programs Tracked: {len(tracker.metrics.program_records)}")

if __name__ == "__main__":
    test_enhanced_logging()