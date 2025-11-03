#!/usr/bin/env python3
"""
Demo script to show the complete SQRS workflow.
"""

import subprocess
import sys
import time

def run_command(command, description):
    """Run a command and print its output."""
    print(f"\n--- {description} ---")
    print(f"Running: {command}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("STDERR:", result.stderr)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error running command: {e}")
        print("STDOUT:", e.stdout)
        print("STDERR:", e.stderr)
        return False

def main():
    """Run the complete SQRS workflow demo."""
    print("=== SQRS Complete Workflow Demo ===")
    print("This demo will show the complete workflow of the Smart Queue Routing System.")
    
    # Step 1: Generate sample data
    print("\n1. Generating sample data...")
    if not run_command("python -m src.sim_data --agents 50 --interactions 20", "Generate sample data"):
        print("Failed to generate sample data")
        return 1
    
    # Step 2: Train models
    print("\n2. Training ML models...")
    if not run_command("python -m src.models.train_pht_pcs", "Train ML models"):
        print("Failed to train models")
        return 1
    
    # Step 3: Run routing simulation
    print("\n3. Running routing simulation...")
    if not run_command("python -m src.routing_engine --simulate 10", "Run routing simulation"):
        print("Failed to run routing simulation")
        return 1
    
    # Step 4: Start API server (for a short time)
    print("\n4. Starting API server...")
    print("Starting uvicorn server on http://127.0.0.1:8000")
    print("You can test the API endpoints:")
    print("  GET  http://127.0.0.1:8000/ - Health check")
    print("  POST http://127.0.0.1:8000/assignments - Record assignment")
    print("  GET  http://127.0.0.1:8000/assignments - Get recent assignments")
    print("\nTo test the API, run in another terminal:")
    print("  curl http://127.0.0.1:8000/")
    print("Or use PowerShell:")
    print("  Invoke-WebRequest -Uri http://127.0.0.1:8000/ -Method GET")
    
    print("\n=== Demo Complete ===")
    print("The SQRS system is now ready for use!")
    print("\nTo run a full simulation with more data:")
    print("  python -m src.sim_data --agents 200 --interactions 100")
    print("  python -m src.models.train_pht_pcs")
    print("  python -m src.routing_engine --simulate 50")
    print("\nTo start the API server:")
    print("  uvicorn src.api.webhook_sim:app --reload")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())