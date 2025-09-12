#!/usr/bin/env python3
"""Demo script showing what the enhanced logs look like."""

import tempfile
from pathlib import Path
from funsearch.metrics_tracker import MetricsTracker

def create_sample_logs():
    """Create sample logs and show their content."""
    
    with tempfile.TemporaryDirectory() as temp_dir:
        log_path = Path(temp_dir)
        tracker = MetricsTracker("demo", log_path)
        
        # Log a few sample programs
        programs = [
            """def robot_v1(input_list):
    # Simple strategy
    if len(input_list) < 3:
        return 1  # append_body
    elif len(input_list) < 6:
        return 2  # make_body_with_legs  
    else:
        return -1  # end sequence""",
        
            """def robot_v2(input_list):
    # More complex strategy
    import random
    if len(input_list) == 1:
        return 7  # end_head
    elif len(input_list) < 5:
        choices = [1, 2, 12, 16]  # body, legs, swing_joint
        return random.choice(choices)
    return -1"""
        ]
        
        robots = [[0, 1, 2, 16, 8, -1], [0, 7, 2, 12, 16, 5, 6]]
        scores = [4.8, 6.2]
        
        for i, (prog, robot, score) in enumerate(zip(programs, robots, scores)):
            tracker.log_program_successful(
                sample=f"sample_{i}",
                score=score,
                island_id=i,
                program_text=prog,
                robot_output=robot
            )
        
        print("📋 SAMPLE LOG CONTENTS:")
        print("=" * 60)
        
        # Show program details log
        if tracker.program_details_log.exists():
            print("\n🔍 PROGRAM DETAILS LOG:")
            with open(tracker.program_details_log, 'r') as f:
                lines = f.readlines()
                for line in lines[:10]:  # Show first 10 lines
                    print(f"  {line.strip()}")
        
        # Show programs archive structure  
        if tracker.programs_archive.exists():
            print(f"\n📦 PROGRAMS ARCHIVE STRUCTURE:")
            import json
            with open(tracker.programs_archive, 'r') as f:
                archive = json.load(f)
            
            for hash_key, data in list(archive.items())[:1]:  # Show one example
                print(f"  Hash: {hash_key}")
                print(f"  Timestamp: {data['timestamp']}")
                print(f"  Program snippet:")
                for line in data['program_text'].split('\n')[:3]:
                    print(f"    {line}")
                print("    ...")
        
        # Show metrics structure
        print(f"\n📊 METRICS SUMMARY:")
        tracker.print_summary()

if __name__ == "__main__":
    create_sample_logs()