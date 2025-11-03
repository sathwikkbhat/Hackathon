import numpy as np
from models.ml_models import HandleTimeModel, SatisfactionModel, generate_sample_training_data

class TestHandleTimeModel:
    def test_model_initialization(self):
        """Test that the handle time model initializes correctly"""
        model = HandleTimeModel()
        assert model.is_trained == False
        assert model.model is not None
    
    def test_prepare_features(self):
        """Test feature preparation for handle time model"""
        model = HandleTimeModel()
        
        data = [{
            'skill_match_score': 0.8,
            'current_workload': 0.5,
            'channel_type': 0,
            'interaction_complexity': 0.3,
            'handle_time': 120.0
        }]
        
        X, y = model.prepare_features(data)
        assert X.shape == (1, 4)
        assert y.shape == (1,)
        assert X[0][0] == 0.8  # skill_match_score
        assert X[0][1] == 0.5  # current_workload
        assert X[0][2] == 0   # channel_type
        assert X[0][3] == 0.3  # interaction_complexity
        assert y[0] == 120.0   # handle_time
    
    def test_predict_without_training(self):
        """Test prediction without training the model"""
        model = HandleTimeModel()
        
        features = {
            'skill_match_score': 0.8,
            'current_workload': 0.5,
            'channel_type': 0,
            'interaction_complexity': 0.3
        }
        
        # Should return default value when not trained
        prediction = model.predict(features)
        assert prediction == 120.0  # Default value
    
    def test_train_and_predict(self):
        """Test training and prediction"""
        model = HandleTimeModel()
        
        # Simple training data
        training_data = [{
            'skill_match_score': 1.0,
            'current_workload': 0.0,
            'channel_type': 1,  # chat
            'interaction_complexity': 0.0,
            'handle_time': 60.0
        }, {
            'skill_match_score': 0.5,
            'current_workload': 0.5,
            'channel_type': 0,  # voice
            'interaction_complexity': 0.5,
            'handle_time': 240.0
        }]
        
        # Train the model
        metrics = model.train(training_data)
        assert model.is_trained == True
        assert 'mse' in metrics
        assert 'r2' in metrics
        assert metrics['samples'] == 2
        
        # Test prediction
        features = {
            'skill_match_score': 1.0,
            'current_workload': 0.0,
            'channel_type': 1,
            'interaction_complexity': 0.0
        }
        
        prediction = model.predict(features)
        assert isinstance(prediction, float)
        assert prediction >= 0

class TestSatisfactionModel:
    def test_model_initialization(self):
        """Test that the satisfaction model initializes correctly"""
        model = SatisfactionModel()
        assert model.is_trained == False
        assert model.model is not None
    
    def test_prepare_features(self):
        """Test feature preparation for satisfaction model"""
        model = SatisfactionModel()
        
        data = [{
            'skill_match_score': 0.8,
            'current_workload': 0.5,
            'previous_satisfaction': 0.7,
            'interaction_complexity': 0.3,
            'satisfaction': 0.9
        }]
        
        X, y = model.prepare_features(data)
        assert X.shape == (1, 4)
        assert y.shape == (1,)
        assert X[0][0] == 0.8  # skill_match_score
        assert X[0][1] == 0.5  # current_workload
        assert X[0][2] == 0.7  # previous_satisfaction
        assert X[0][3] == 0.3  # interaction_complexity
        assert y[0] == 0.9      # satisfaction
    
    def test_predict_without_training(self):
        """Test prediction without training the model"""
        model = SatisfactionModel()
        
        features = {
            'skill_match_score': 0.8,
            'current_workload': 0.5,
            'previous_satisfaction': 0.7,
            'interaction_complexity': 0.3
        }
        
        # Should return default value when not trained
        prediction = model.predict(features)
        assert prediction == 0.7  # Default value
    
    def test_train_and_predict(self):
        """Test training and prediction"""
        model = SatisfactionModel()
        
        # Simple training data
        training_data = [{
            'skill_match_score': 1.0,
            'current_workload': 0.0,
            'previous_satisfaction': 0.8,
            'interaction_complexity': 0.0,
            'satisfaction': 0.95
        }, {
            'skill_match_score': 0.3,
            'current_workload': 0.8,
            'previous_satisfaction': 0.5,
            'interaction_complexity': 0.7,
            'satisfaction': 0.3
        }]
        
        # Train the model
        metrics = model.train(training_data)
        assert model.is_trained == True
        assert 'mse' in metrics
        assert 'r2' in metrics
        assert metrics['samples'] == 2
        
        # Test prediction
        features = {
            'skill_match_score': 1.0,
            'current_workload': 0.0,
            'previous_satisfaction': 0.8,
            'interaction_complexity': 0.0
        }
        
        prediction = model.predict(features)
        assert isinstance(prediction, float)
        assert 0.0 <= prediction <= 1.0

def test_generate_sample_training_data():
    """Test generation of sample training data"""
    handle_time_data, satisfaction_data = generate_sample_training_data(100)
    
    assert len(handle_time_data) == 100
    assert len(satisfaction_data) == 100
    
    # Check handle time data structure
    sample_ht = handle_time_data[0]
    assert 'skill_match_score' in sample_ht
    assert 'current_workload' in sample_ht
    assert 'channel_type' in sample_ht
    assert 'interaction_complexity' in sample_ht
    assert 'handle_time' in sample_ht
    
    # Check satisfaction data structure
    sample_sat = satisfaction_data[0]
    assert 'skill_match_score' in sample_sat
    assert 'current_workload' in sample_sat
    assert 'previous_satisfaction' in sample_sat
    assert 'interaction_complexity' in sample_sat
    assert 'satisfaction' in sample_sat
    
    # Check value ranges
    assert 0 <= sample_ht['skill_match_score'] <= 1
    assert 0 <= sample_ht['current_workload'] <= 1
    assert sample_ht['channel_type'] in [0, 1]
    assert 0 <= sample_ht['interaction_complexity'] <= 1
    assert sample_ht['handle_time'] >= 0
    
    assert 0 <= sample_sat['skill_match_score'] <= 1
    assert 0 <= sample_sat['current_workload'] <= 1
    assert 0 <= sample_sat['previous_satisfaction'] <= 1
    assert 0 <= sample_sat['interaction_complexity'] <= 1
    assert 0 <= sample_sat['satisfaction'] <= 1