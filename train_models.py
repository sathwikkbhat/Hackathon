#!/usr/bin/env python3
"""
Script to train the ML models for the SQRS system.
"""

from models.ml_models import train_and_save_models

if __name__ == "__main__":
    print("Training ML models for SQRS...")
    print("=" * 40)
    
    try:
        train_and_save_models()
        print("\n" + "=" * 40)
        print("Model training completed successfully!")
    except Exception as e:
        print(f"Error during model training: {e}")
        raise