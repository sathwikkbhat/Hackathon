#!/usr/bin/env python3
"""
Main entry point for the SQRS system.
"""

import sys
import argparse
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="SQRS - Smart Queue Routing System")
    parser.add_argument(
        "command",
        choices=["simulate", "api", "train", "demo", "test"],
        help="Command to run"
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port for API server (default: 8000)"
    )
    
    args = parser.parse_args()
    
    if args.command == "simulate":
        print("Starting SQRS Simulation...")
        from run_simulation import run_simulation
        run_simulation()
        
    elif args.command == "api":
        print(f"Starting SQRS API Server on port {args.port}...")
        import uvicorn
        from api.main import app
        uvicorn.run(app, host="0.0.0.0", port=args.port)
        
    elif args.command == "train":
        print("Training ML Models...")
        from train_models import train_and_save_models
        train_and_save_models()
        
    elif args.command == "demo":
        print("Running SQRS Demo...")
        from demo import demo_basic_routing
        demo_basic_routing()
        
    elif args.command == "test":
        print("Running Unit Tests...")
        import subprocess
        result = subprocess.run([sys.executable, "-m", "pytest", "tests/", "-v"])
        sys.exit(result.returncode)

if __name__ == "__main__":
    main()