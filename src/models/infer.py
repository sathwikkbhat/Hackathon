"""
Inference module for PHT and PCS prediction models.
"""

import numpy as np
import joblib
from src.models.features import compose_feature_vector, flatten_features

# Global model instances
_pht_model = None
_pcs_model = None

def load_models():
    """Load trained models."""
    global _pht_model, _pcs_model
    
    try:
        _pht_model = joblib.load('src/models/pht_model.joblib')
        _pcs_model = joblib.load('src/models/pcs_model.joblib')
        print("Models loaded successfully")
    except FileNotFoundError:
        print("Model files not found. Using fallback predictions.")
        _pht_model = None
        _pcs_model = None

def predict_pht(agent, interaction):
    """Predict handle time for an agent-interaction pair."""
    if _pht_model is None:
        # Fallback prediction based on features
        features = compose_feature_vector(agent, interaction)
        base_pht = agent['PerfHistory']['AvgPHT']
        skill_factor = 1.0 - (features['skill_match_ratio'] * 0.3)
        complexity_factor = features['interaction_complexity']
        channel_factor = 1.5 if interaction['Channel'] == 'Voice' else 1.0
        
        return max(30, base_pht * skill_factor * complexity_factor * channel_factor)
    
    # Use trained model
    features = compose_feature_vector(agent, interaction)
    X = flatten_features(features).reshape(1, -1)
    prediction = _pht_model.predict(X)[0]
    return max(30, prediction)  # Ensure minimum of 30 seconds

def predict_pcs(agent, interaction):
    """Predict customer satisfaction for an agent-interaction pair."""
    if _pcs_model is None:
        # Fallback prediction based on features
        features = compose_feature_vector(agent, interaction)
        base_pcs = agent['PerfHistory']['AvgPCS']
        skill_factor = features['skill_match_ratio'] * 0.2
        idle_factor = min(1.0, features['agent_idle_time'] / 3600) * 0.1
        
        prediction = max(1.0, min(5.0, base_pcs + skill_factor + idle_factor))
        return prediction
    
    # Use trained model
    features = compose_feature_vector(agent, interaction)
    X = flatten_features(features).reshape(1, -1)
    prediction = _pcs_model.predict(X)[0]
    return max(1.0, min(5.0, prediction))  # Ensure within 1-5 range

# Load models on import
load_models()

# Test function
def test_inference():
    """Test inference functions."""
    # Mock agent and interaction
    agent = {
        'AgentID': 'test_agent',
        'State': 'Available',
        'SkillProfile': {'Billing': 3, 'Technical_Support': 4},
        'ActiveInteractions': {'Voice': 0, 'Chat': 0, 'Email': 0},
        'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5},
        'PerfHistory': {'AvgPHT': 120.0, 'AvgPCS': 4.0},
        'LastAvailableTs': '2023-01-01T12:00:00'
    }
    
    interaction = {
        'InteractionID': 'test_int',
        'Channel': 'Chat',
        'RequiredSkills': {'Billing': 2},
        'PriorityScore': 5,
        'SimulatedComplexity': 1.0
    }
    
    # Test predictions
    pht = predict_pht(agent, interaction)
    pcs = predict_pcs(agent, interaction)
    
    print(f"Predicted PHT: {pht:.2f} seconds")
    print(f"Predicted PCS: {pcs:.2f} stars")
    
    # Check realistic ranges
    assert 30 <= pht <= 1200, f"PHT {pht} outside realistic range"
    assert 1.0 <= pcs <= 5.0, f"PCS {pcs} outside realistic range"
    
    print("Inference tests passed")

if __name__ == "__main__":
    test_inference()