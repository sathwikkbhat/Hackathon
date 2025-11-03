"""
Training pipeline for PHT and PCS prediction models.
"""

import json
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, accuracy_score, f1_score
import joblib
from src.models.features import compose_feature_vector

def flatten_features(feature_vector):
    """Flatten feature vector for model input."""
    flattened = []
    
    # Add scalar features
    flattened.append(feature_vector['agent_avg_pht'])
    flattened.append(feature_vector['agent_avg_pcs'])
    flattened.append(feature_vector['agent_current_load'])
    flattened.append(feature_vector['agent_idle_time'])
    flattened.append(feature_vector['skill_match_ratio'])
    flattened.append(feature_vector['interaction_priority'])
    flattened.append(feature_vector['interaction_complexity'])
    flattened.append(feature_vector['time_of_day'])
    
    # Add vector features (skill levels and channel flags)
    flattened.extend(feature_vector['agent_skill_levels'])
    flattened.extend(feature_vector['channel_flag'])
    
    return np.array(flattened)

def generate_training_data(agents_file, interactions_file, samples=1000):
    """Generate training data by pairing agents with interactions."""
    # Load data
    with open(agents_file, 'r') as f:
        agents = json.load(f)
    
    with open(interactions_file, 'r') as f:
        interactions = json.load(f)
    
    # Generate synthetic training data
    X = []
    y_pht = []
    y_pcs = []
    
    for _ in range(samples):
        # Randomly select agent and interaction
        agent = np.random.choice(agents)
        interaction = np.random.choice(interactions)
        
        # Compute features
        features = compose_feature_vector(agent, interaction)
        X.append(flatten_features(features))
        
        # Generate synthetic targets based on features
        # PHT: influenced by agent history, skill match, complexity, channel
        base_pht = agent['PerfHistory']['AvgPHT']
        skill_factor = 1.0 - (features['skill_match_ratio'] * 0.3)  # Better skills = faster
        complexity_factor = features['interaction_complexity']  # Higher complexity = longer
        channel_factor = 1.5 if interaction['Channel'] == 'Voice' else 1.0  # Voice takes longer
        noise = np.random.normal(0, 30)  # Add some noise
        
        pht = max(30, base_pht * skill_factor * complexity_factor * channel_factor + noise)
        y_pht.append(pht)
        
        # PCS: influenced by agent history, skill match, idle time
        base_pcs = agent['PerfHistory']['AvgPCS']
        skill_factor = features['skill_match_ratio'] * 0.2  # Better skills = higher satisfaction
        idle_factor = min(1.0, features['agent_idle_time'] / 3600) * 0.1  # More idle = slightly higher satisfaction
        noise = np.random.normal(0, 0.2)  # Add some noise
        
        pcs = max(1.0, min(5.0, base_pcs + skill_factor + idle_factor + noise))
        y_pcs.append(pcs)
    
    return np.array(X), np.array(y_pht), np.array(y_pcs)

def train_pht_model(X, y):
    """Train PHT prediction model."""
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Train model
    model = RandomForestRegressor(
        n_estimators=50,
        max_depth=6,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    
    print(f"PHT Model - MAE: {mae:.2f}")
    print(f"PHT Model - Mean PHT: {np.mean(y_test):.2f}")
    print(f"PHT Model - MAE as % of mean: {(mae / np.mean(y_test)) * 100:.1f}%")
    
    return model, X_test, y_test, y_pred

def train_pcs_model(X, y):
    """Train PCS prediction model."""
    # Convert to classification problem (1-5 stars)
    y_class = np.round(y).astype(int)
    y_class = np.clip(y_class, 1, 5)  # Ensure within 1-5 range
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y_class, test_size=0.2, random_state=42)
    
    # Train model
    model = RandomForestClassifier(
        n_estimators=50,
        max_depth=6,
        random_state=42,
        n_jobs=-1
    )
    model.fit(X_train, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='weighted')
    
    print(f"PCS Model - Accuracy: {accuracy:.3f}")
    print(f"PCS Model - F1 Score: {f1:.3f}")
    
    return model, X_test, y_test, y_pred

def main():
    """Main training function."""
    print("Generating training data...")
    X, y_pht, y_pcs = generate_training_data('sample_agents.json', 'sample_interactions.json', samples=2000)
    
    print(f"Generated {len(X)} training samples")
    print(f"Feature vector dimension: {X.shape[1]}")
    
    # Train PHT model
    print("\nTraining PHT model...")
    pht_model, X_test_pht, y_test_pht, y_pred_pht = train_pht_model(X, y_pht)
    
    # Check if MAE < 40% of mean PHT
    mean_pht = np.mean(y_test_pht)
    mae = mean_absolute_error(y_test_pht, y_pred_pht)
    mae_percentage = (mae / mean_pht) * 100
    
    if mae_percentage < 40:
        print("PHT MAE < 40% of mean PHT")
    else:
        print(f"PHT MAE ({mae_percentage:.1f}%) >= 40% of mean PHT")
    
    # Train PCS model
    print("\nTraining PCS model...")
    pcs_model, X_test_pcs, y_test_pcs, y_pred_pcs = train_pcs_model(X, y_pcs)
    
    # Check if F1 > 0.5
    f1 = f1_score(y_test_pcs, y_pred_pcs, average='weighted')
    if f1 > 0.5:
        print("PCS F1 > 0.5")
    else:
        print(f"PCS F1 ({f1:.3f}) <= 0.5")
    
    # Save models
    print("\nSaving models...")
    joblib.dump(pht_model, 'src/models/pht_model.joblib')
    joblib.dump(pcs_model, 'src/models/pcs_model.joblib')
    print("Models saved to src/models/")

if __name__ == "__main__":
    main()