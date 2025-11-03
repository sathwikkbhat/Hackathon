#!/usr/bin/env python3
"""
Utility script to verify the project structure and run basic checks.
"""

import os
import sys

def check_project_structure():
    """Check if all required files and directories exist"""
    required_paths = [
        "README.md",
        "requirements.txt",
        "routing_engine.py",
        "run_simulation.py",
        "train_models.py",
        "demo.py",
        "models/",
        "models/__init__.py",
        "models/data_models.py",
        "models/ml_models.py",
        "api/",
        "api/__init__.py",
        "api/main.py",
        "tests/",
        "tests/__init__.py",
        "tests/conftest.py",
        "tests/test_data_models.py",
        "tests/test_routing_engine.py",
        "tests/test_ml_models.py",
        "tests/test_api.py"
    ]
    
    missing_paths = []
    for path in required_paths:
        if not os.path.exists(path):
            missing_paths.append(path)
    
    if missing_paths:
        print("❌ Missing required paths:")
        for path in missing_paths:
            print(f"  - {path}")
        return False
    else:
        print("✅ All required paths exist")
        return True

def check_python_imports():
    """Check if we can import the main modules"""
    try:
        import routing_engine
        print("✅ routing_engine import successful")
    except ImportError as e:
        print(f"❌ routing_engine import failed: {e}")
        return False
    
    try:
        from models import data_models
        print("✅ models.data_models import successful")
    except ImportError as e:
        print(f"❌ models.data_models import failed: {e}")
        return False
    
    try:
        from models import ml_models
        print("✅ models.ml_models import successful")
    except ImportError as e:
        print(f"❌ models.ml_models import failed: {e}")
        return False
    
    try:
        from api import main
        print("✅ api.main import successful")
    except ImportError as e:
        print(f"❌ api.main import failed: {e}")
        return False
    
    return True

def main():
    print("=== SQRS Project Structure Checker ===\n")
    
    structure_ok = check_project_structure()
    print()
    
    imports_ok = check_python_imports()
    print()
    
    if structure_ok and imports_ok:
        print("🎉 All checks passed! Project is ready.")
        return 0
    else:
        print("❌ Some checks failed. Please review the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())