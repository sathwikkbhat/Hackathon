#!/usr/bin/env python3
"""
Final verification script for the SQRS system.
This script runs a complete check of all components.
"""

import sys
import os
import time
import subprocess

def check_file_exists(filepath):
    """Check if a file exists."""
    if os.path.exists(filepath):
        print(f"  ✅ {filepath}")
        return True
    else:
        print(f"  ❌ {filepath}")
        return False

def run_python_module(module):
    """Run a Python module and check if it succeeds."""
    try:
        result = subprocess.run([sys.executable, "-m", module], 
                              capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            print(f"  ✅ {module}")
            return True
        else:
            print(f"  ❌ {module} - {result.stderr[:100]}")
            return False
    except subprocess.TimeoutExpired:
        print(f"  ❌ {module} - Timeout")
        return False
    except Exception as e:
        print(f"  ❌ {module} - {e}")
        return False

def main():
    print("=== SQRS Final Verification ===\n")
    
    start_time = time.time()
    
    # Check required files
    print("1. Checking required files...")
    required_files = [
        "README.md",
        "requirements.txt",
        "src/config.py",
        "src/sim_data.py",
        "src/data_layer.py",
        "src/filter_engine.py",
        "src/models/features.py",
        "src/models/train_pht_pcs.py",
        "src/models/infer.py",
        "src/scoring_utils.py",
        "src/routing_score.py",
        "src/routing_engine.py",
        "src/api/webhook_sim.py",
        "tests/test_routing_correctness.py",
        "tests/test_capacity_rules.py"
    ]
    
    file_checks = [check_file_exists(f) for f in required_files]
    files_ok = all(file_checks)
    
    # Run module tests
    print("\n2. Running module tests...")
    modules_to_test = [
        "src.sim_data",
        "src.filter_engine",
        "src.scoring_utils",
        "src.routing_score",
        "src.models.infer",
        "tests.test_routing_correctness",
        "tests.test_capacity_rules"
    ]
    
    module_checks = [run_python_module(m) for m in modules_to_test]
    modules_ok = all(module_checks)
    
    end_time = time.time()
    
    # Summary
    print("\n=== Verification Summary ===")
    print(f"File checks: {'✅ All passed' if files_ok else '❌ Some failed'}")
    print(f"Module tests: {'✅ All passed' if modules_ok else '❌ Some failed'}")
    print(f"Time taken: {end_time - start_time:.2f} seconds")
    
    if files_ok and modules_ok:
        print("\n🎉 All verifications passed! SQRS is ready for use.")
        print("\nTo run the full system:")
        print("  1. Generate data: python -m src.sim_data --agents 200 --interactions 200")
        print("  2. Train models: python -m src.models.train_pht_pcs")
        print("  3. Run simulation: python -m src.routing_engine --simulate 50")
        print("  4. Start API: uvicorn src.api.webhook_sim:app --reload")
        return 0
    else:
        print("\n❌ Some verifications failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())