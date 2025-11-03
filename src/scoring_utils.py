"""
Scoring utilities for the SQRS system.
Provides normalization functions and skill matching calculations.
"""

import numpy as np
import math

def normalize(x, min_val, max_val):
    """
    Normalize a value to [0,1] range.
    
    Args:
        x: Value to normalize
        min_val: Minimum possible value
        max_val: Maximum possible value
    
    Returns:
        Normalized value in [0,1]
    """
    if max_val == min_val:
        return 0.5  # Avoid division by zero
    return max(0.0, min(1.0, (x - min_val) / (max_val - min_val)))

def skill_match_score(agent_skill_profile, required_skills):
    """
    Calculate skill match score between agent and required skills.
    
    Implementation: sum_over_skills min(agent_level/req_level, 1) * (weight per skill) / sum(weights)
    Use equal weights by default; output 0-1.
    
    Args:
        agent_skill_profile: Dict of skill_name -> agent_level
        required_skills: Dict of skill_name -> required_level
    
    Returns:
        Skill match score in [0,1]
    """
    if not required_skills:
        return 1.0
    
    total_weight = 0
    matched_weight = 0
    
    for skill, required_level in required_skills.items():
        total_weight += required_level
        agent_level = agent_skill_profile.get(skill, 0)
        # min(agent_level/req_level, 1) * required_level
        matched_weight += min(agent_level, required_level)
    
    if total_weight == 0:
        return 1.0
    
    return matched_weight / total_weight

def idle_score(agent_idle_time_seconds):
    """
    Calculate idle score where higher = more idle.
    
    Args:
        agent_idle_time_seconds: Idle time in seconds
    
    Returns:
        Normalized score in [0,1]
    """
    # Use tanh scaling: tanh(x/3600) to normalize idle time
    # 3600 seconds = 1 hour reference point
    normalized_idle = math.tanh(agent_idle_time_seconds / 3600.0)
    return normalized_idle

def capacity_penalty(agent_active_total, agent_total_max):
    """
    Calculate capacity penalty.
    
    Args:
        agent_active_total: Current total active interactions
        agent_total_max: Maximum total interactions allowed
    
    Returns:
        Penalty in [0,1] where 1 means cannot accept
    """
    if agent_total_max == 0:
        return 1.0
    
    # Linear penalty as we approach capacity
    penalty = agent_active_total / agent_total_max
    return max(0.0, min(1.0, penalty))

def compose_feature_vector(agent, interaction):
    """
    Compose a feature vector for model prediction.
    
    Args:
        agent: Agent object
        interaction: Interaction object
    
    Returns:
        Dict of normalized features
    """
    features = {}
    
    # Agent features
    features['agent_avg_pht'] = agent['PerfHistory']['AvgPHT']
    features['agent_avg_pcs'] = agent['PerfHistory']['AvgPCS']
    
    # Skill matching
    features['skill_match'] = skill_match_score(agent['SkillProfile'], interaction['RequiredSkills'])
    
    # Load and idle time
    features['agent_current_load'] = sum(agent['ActiveInteractions'].values())
    from datetime import datetime
    last_available = datetime.fromisoformat(agent['LastAvailableTs'])
    now = datetime.now()
    idle_time = (now - last_available).total_seconds()
    features['agent_idle_time'] = idle_time
    
    # Interaction features
    features['channel'] = interaction['Channel']
    features['priority'] = interaction['PriorityScore']
    features['complexity'] = interaction['SimulatedComplexity']
    
    return features

# Unit tests
def test_normalize():
    """Test normalize function."""
    # Test basic normalization
    assert abs(normalize(5, 0, 10) - 0.5) < 0.001
    assert abs(normalize(0, 0, 10) - 0.0) < 0.001
    assert abs(normalize(10, 0, 10) - 1.0) < 0.001
    
    # Test edge cases
    assert abs(normalize(5, 5, 5) - 0.5) < 0.001  # Same min/max
    assert abs(normalize(-5, 0, 10) - 0.0) < 0.001  # Below range
    assert abs(normalize(15, 0, 10) - 1.0) < 0.001  # Above range
    
    print("✅ normalize tests passed")

def test_skill_match_score():
    """Test skill_match_score function."""
    # Test perfect match
    agent_skills = {'Billing': 5, 'Technical_Support': 3}
    required_skills = {'Billing': 3}
    score = skill_match_score(agent_skills, required_skills)
    assert abs(score - 1.0) < 0.001  # Perfect match (5 >= 3)
    
    # Test partial match
    required_skills = {'Billing': 5, 'Technical_Support': 5}  # Higher requirements
    score = skill_match_score(agent_skills, required_skills)
    expected = (min(5, 5) + min(3, 5)) / (5 + 5)  # (5 + 3) / 10 = 0.8
    assert abs(score - expected) < 0.001
    
    # Test no match
    required_skills = {'Sales': 3}  # Skill agent doesn't have
    score = skill_match_score(agent_skills, required_skills)
    assert abs(score - 0.0) < 0.001
    
    # Test empty requirements
    score = skill_match_score(agent_skills, {})
    assert abs(score - 1.0) < 0.001
    
    print("✅ skill_match_score tests passed")

def test_idle_score():
    """Test idle_score function."""
    # Test increasing idle time gives higher scores
    score1 = idle_score(0)
    score2 = idle_score(3600)  # 1 hour
    score3 = idle_score(7200)  # 2 hours
    
    assert 0 <= score1 <= 1
    assert 0 <= score2 <= 1
    assert 0 <= score3 <= 1
    assert score1 <= score2 <= score3  # Increasing idle time
    
    print("✅ idle_score tests passed")

def test_capacity_penalty():
    """Test capacity_penalty function."""
    # Test various capacity scenarios
    penalty = capacity_penalty(0, 5)  # No load
    assert abs(penalty - 0.0) < 0.001
    
    penalty = capacity_penalty(2, 5)  # 40% load
    assert abs(penalty - 0.4) < 0.001
    
    penalty = capacity_penalty(5, 5)  # Full capacity
    assert abs(penalty - 1.0) < 0.001
    
    penalty = capacity_penalty(6, 5)  # Over capacity
    assert abs(penalty - 1.0) < 0.001  # Clamped to 1.0
    
    # Test zero capacity
    penalty = capacity_penalty(1, 0)
    assert abs(penalty - 1.0) < 0.001
    
    print("✅ capacity_penalty tests passed")

if __name__ == "__main__":
    # Run all tests
    test_normalize()
    test_skill_match_score()
    test_idle_score()
    test_capacity_penalty()
    print("✅ All scoring_utils tests passed")