#!/usr/bin/env python3
"""
Final verification script for the SQRS system.
This script runs a complete check of all components.
"""

import sys
import os
import time

def check_project_structure():
    """Verify all required files exist"""
    print("1. Checking project structure...")
    
    required_files = [
        "README.md",
        "requirements.txt",
        "routing_engine.py",
        "run_simulation.py",
        "train_models.py",
        "demo.py",
        "sqrs.py",
        "models/data_models.py",
        "models/ml_models.py",
        "api/main.py",
        "tests/test_data_models.py",
        "tests/test_routing_engine.py"
    ]
    
    missing = []
    for file in required_files:
        if not os.path.exists(file):
            missing.append(file)
    
    if missing:
        print(f"   ❌ Missing files: {missing}")
        return False
    else:
        print("   ✅ All required files present")
        return True

def check_imports():
    """Verify all modules can be imported"""
    print("2. Checking Python imports...")
    
    try:
        import routing_engine
        import models.data_models
        import models.ml_models
        import api.main
        print("   ✅ All imports successful")
        return True
    except ImportError as e:
        print(f"   ❌ Import error: {e}")
        return False

def check_models():
    """Verify ML models can be loaded"""
    print("3. Checking ML models...")
    
    try:
        from routing_engine import RoutingEngine
        engine = RoutingEngine()
        print("   ✅ ML models loaded successfully")
        return True
    except Exception as e:
        print(f"   ❌ Model loading error: {e}")
        return False

def run_basic_test():
    """Run a basic routing test"""
    print("4. Running basic routing test...")
    
    try:
        from routing_engine import RoutingEngine
        from models.data_models import Agent, Skill, ChannelType, Interaction
        
        # Create engine and simple agent
        engine = RoutingEngine()
        skill = Skill("test", "Test Skill")
        agent = Agent("test_agent", "Test Agent", [skill])
        engine.add_agent(agent)
        
        # Create interaction and route it
        interaction = Interaction("test_int", ChannelType.CHAT, [skill], "test_customer")
        result = engine.find_best_agent(interaction)
        
        if result:
            print("   ✅ Basic routing test passed")
            return True
        else:
            print("   ❌ Basic routing test failed")
            return False
    except Exception as e:
        print(f"   ❌ Test error: {e}")
        return False

def main():
    print("=== SQRS Final Verification ===\n")
    
    start_time = time.time()
    
    # Run all checks
    checks = [
        check_project_structure,
        check_imports,
        check_models,
        run_basic_test
    ]
    
    results = []
    for check in checks:
        try:
            result = check()
            results.append(result)
        except Exception as e:
            print(f"   ❌ Check failed with exception: {e}")
            results.append(False)
        print()
    
    end_time = time.time()
    
    # Summary
    passed = sum(results)
    total = len(results)
    
    print("=== Verification Summary ===")
    print(f"Checks passed: {passed}/{total}")
    print(f"Time taken: {end_time - start_time:.2f} seconds")
    
    if passed == total:
        print("\n🎉 All verifications passed! SQRS is ready for use.")
        return 0
    else:
        print("\n❌ Some verifications failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())