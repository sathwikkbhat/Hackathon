import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import joblib
from typing import List, Tuple
import pandas as pd

class HandleTimeModel:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.is_trained = False
    
    def prepare_features(self, data: List[dict]) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare features for training/prediction.
        Expected data fields:
        - skill_match_score: float (0-1)
        - current_workload: float (0-1)
        - channel_type: int (0 for voice, 1 for chat)
        - interaction_complexity: float (0-1)
        """
        features = []
        targets = []
        
        for record in data:
            feature_vector = [
                record['skill_match_score'],
                record['current_workload'],
                record['channel_type'],
                record['interaction_complexity']
            ]
            features.append(feature_vector)
            
            if 'handle_time' in record:
                targets.append(record['handle_time'])
        
        X = np.array(features)
        y = np.array(targets) if targets else None
        
        return X, y
    
    def train(self, training_data: List[dict]):
        """Train the handle time prediction model"""
        X, y = self.prepare_features(training_data)
        
        if len(X) == 0 or y is None:
            raise ValueError("Training data is empty or missing target values")
        
        self.model.fit(X, y)
        self.is_trained = True
        
        # Calculate training metrics
        y_pred = self.model.predict(X)
        mse = mean_squared_error(y, y_pred)
        r2 = r2_score(y, y_pred)
        
        return {
            'mse': mse,
            'r2': r2,
            'samples': len(X)
        }
    
    def predict(self, features: dict) -> float:
        """Predict handle time for given features"""
        if not self.is_trained:
            # Return a default value if not trained
            return 120.0  # 2 minutes default
        
        X, _ = self.prepare_features([features])
        prediction = self.model.predict(X)[0]
        return max(0, prediction)  # Ensure non-negative
    
    def save_model(self, filepath: str):
        """Save the trained model to disk"""
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        joblib.dump(self.model, filepath)
    
    def load_model(self, filepath: str):
        """Load a trained model from disk"""
        self.model = joblib.load(filepath)
        self.is_trained = True

class SatisfactionModel:
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.is_trained = False
    
    def prepare_features(self, data: List[dict]) -> Tuple[np.ndarray, np.ndarray]:
        """
        Prepare features for training/prediction.
        Expected data fields:
        - skill_match_score: float (0-1)
        - current_workload: float (0-1)
        - previous_satisfaction: float (0-1)
        - interaction_complexity: float (0-1)
        """
        features = []
        targets = []
        
        for record in data:
            feature_vector = [
                record['skill_match_score'],
                record['current_workload'],
                record['previous_satisfaction'],
                record['interaction_complexity']
            ]
            features.append(feature_vector)
            
            if 'satisfaction' in record:
                targets.append(record['satisfaction'])
        
        X = np.array(features)
        y = np.array(targets) if targets else None
        
        return X, y
    
    def train(self, training_data: List[dict]):
        """Train the satisfaction prediction model"""
        X, y = self.prepare_features(training_data)
        
        if len(X) == 0 or y is None:
            raise ValueError("Training data is empty or missing target values")
        
        self.model.fit(X, y)
        self.is_trained = True
        
        # Calculate training metrics
        y_pred = self.model.predict(X)
        mse = mean_squared_error(y, y_pred)
        r2 = r2_score(y, y_pred)
        
        return {
            'mse': mse,
            'r2': r2,
            'samples': len(X)
        }
    
    def predict(self, features: dict) -> float:
        """Predict satisfaction for given features"""
        if not self.is_trained:
            # Return a default value if not trained
            return 0.7  # 0.7 default satisfaction
        
        X, _ = self.prepare_features([features])
        prediction = self.model.predict(X)[0]
        # Ensure prediction is between 0 and 1
        return max(0.0, min(1.0, prediction))
    
    def save_model(self, filepath: str):
        """Save the trained model to disk"""
        if not self.is_trained:
            raise ValueError("Model must be trained before saving")
        joblib.dump(self.model, filepath)
    
    def load_model(self, filepath: str):
        """Load a trained model from disk"""
        self.model = joblib.load(filepath)
        self.is_trained = True

def generate_sample_training_data(num_samples: int = 1000) -> Tuple[List[dict], List[dict]]:
    """
    Generate sample training data for both models.
    In a real scenario, this would come from historical data.
    """
    np.random.seed(42)  # For reproducible results
    
    handle_time_data = []
    satisfaction_data = []
    
    for i in range(num_samples):
        # Generate random features
        skill_match = np.random.beta(2, 2)  # Beta distribution for realistic skill matching
        workload = np.random.beta(2, 3)     # More low workload values
        channel_type = np.random.choice([0, 1])  # 0: voice, 1: chat
        complexity = np.random.beta(2, 3)   # More simple interactions
        
        # Generate handle time based on features (with some noise)
        base_time = 180 if channel_type == 0 else 90
        workload_effect = workload * 60  # Up to 60s extra for high workload
        skill_effect = (1 - skill_match) * 90  # Up to 90s extra for poor skill match
        complexity_effect = complexity * 120  # Up to 120s extra for complex interactions
        noise = np.random.normal(0, 15)  # Normal noise
        
        handle_time = max(30, base_time + workload_effect + skill_effect + complexity_effect + noise)
        
        # Generate satisfaction based on features (with some noise)
        base_satisfaction = 0.7
        skill_effect = skill_match * 0.25  # Up to 0.25 increase for good skill match
        workload_effect = -workload * 0.3   # Up to 0.3 decrease for high workload
        complexity_effect = -complexity * 0.2  # Up to 0.2 decrease for complex interactions
        noise = np.random.normal(0, 0.05)   # Normal noise
        
        satisfaction = max(0.0, min(1.0, base_satisfaction + skill_effect + workload_effect + complexity_effect + noise))
        
        # Add to datasets
        handle_time_data.append({
            'skill_match_score': skill_match,
            'current_workload': workload,
            'channel_type': channel_type,
            'interaction_complexity': complexity,
            'handle_time': handle_time
        })
        
        satisfaction_data.append({
            'skill_match_score': skill_match,
            'current_workload': workload,
            'previous_satisfaction': np.random.beta(2, 2),  # Previous satisfaction
            'interaction_complexity': complexity,
            'satisfaction': satisfaction
        })
    
    return handle_time_data, satisfaction_data

def train_and_save_models():
    """Train models on sample data and save them"""
    print("Generating sample training data...")
    handle_time_data, satisfaction_data = generate_sample_training_data(2000)
    
    print(f"Generated {len(handle_time_data)} samples for handle time model")
    print(f"Generated {len(satisfaction_data)} samples for satisfaction model")
    
    # Train handle time model
    print("\nTraining Handle Time Model...")
    ht_model = HandleTimeModel()
    ht_metrics = ht_model.train(handle_time_data)
    print(f"Handle Time Model - MSE: {ht_metrics['mse']:.2f}, R²: {ht_metrics['r2']:.3f}")
    ht_model.save_model('models/handle_time_model.pkl')
    print("Handle Time Model saved to models/handle_time_model.pkl")
    
    # Train satisfaction model
    print("\nTraining Satisfaction Model...")
    sat_model = SatisfactionModel()
    sat_metrics = sat_model.train(satisfaction_data)
    print(f"Satisfaction Model - MSE: {sat_metrics['mse']:.4f}, R²: {sat_metrics['r2']:.3f}")
    sat_model.save_model('models/satisfaction_model.pkl')
    print("Satisfaction Model saved to models/satisfaction_model.pkl")
    
    return ht_model, sat_model

if __name__ == "__main__":
    train_and_save_models()