"""
Feature engineering for the SQRS system.
Computes features for PHT and PCS prediction models.
"""

import numpy as np
from datetime import datetime

def compute_agent_avg_pht(agent):
    """Get agent's average handle time from performance history."""
    return agent['PerfHistory']['AvgPHT']

def compute_agent_avg_pcs(agent):
    """Get agent's average customer satisfaction from performance history."""
    return agent['PerfHistory']['AvgPCS']

def compute_agent_skill_levels(agent):
    """Get agent's skill levels as a vector."""
    from src.config import SKILL_NAMES
    return [agent['SkillProfile'].get(skill, 0) for skill in SKILL_NAMES]

def compute_skill_match_ratio(agent, interaction):
    """Compute skill match ratio between agent and interaction requirements."""
    required_skills = interaction['RequiredSkills']
    if not required_skills:
        return 1.0
    
    total_weight = 0
    matched_weight = 0
    
    for skill, required_level in required_skills.items():
        total_weight += required_level
        agent_level = agent['SkillProfile'].get(skill, 0)
        matched_weight += min(agent_level, required_level)
    
    if total_weight == 0:
        return 1.0
    
    return matched_weight / total_weight

def compute_agent_current_load(agent):
    """Compute agent's current load as total active interactions."""
    return sum(agent['ActiveInteractions'].values())

def compute_channel_flag(interaction):
    """Get channel flag (one-hot encoding)."""
    from src.config import CHANNELS
    channel = interaction['Channel']
    return [1 if c == channel else 0 for c in CHANNELS]

def compute_interaction_priority(interaction):
    """Get interaction priority score."""
    return interaction['PriorityScore']

def compute_interaction_complexity(interaction):
    """Get interaction complexity."""
    return interaction['SimulatedComplexity']

def compute_time_of_day():
    """Get time of day feature (normalized hour)."""
    now = datetime.now()
    return now.hour / 24.0

def compute_agent_idle_time(agent):
    """Compute agent idle time in seconds."""
    last_available = datetime.fromisoformat(agent['LastAvailableTs'])
    now = datetime.now()
    return (now - last_available).total_seconds()

def compose_feature_vector(agent, interaction):
    """Compose a feature vector for model prediction."""
    features = {}
    
    # Agent features
    features['agent_avg_pht'] = compute_agent_avg_pht(agent)
    features['agent_avg_pcs'] = compute_agent_avg_pcs(agent)
    features['agent_skill_levels'] = compute_agent_skill_levels(agent)
    features['agent_current_load'] = compute_agent_current_load(agent)
    features['agent_idle_time'] = compute_agent_idle_time(agent)
    
    # Interaction features
    features['skill_match_ratio'] = compute_skill_match_ratio(agent, interaction)
    features['channel_flag'] = compute_channel_flag(interaction)
    features['interaction_priority'] = compute_interaction_priority(interaction)
    features['interaction_complexity'] = compute_interaction_complexity(interaction)
    features['time_of_day'] = compute_time_of_day()
    
    return features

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