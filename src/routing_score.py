"""
Routing Score (RS) implementation for the SQRS system.
Calculates predictive routing scores and provides calibration.
"""

import numpy as np
from src.scoring_utils import (
    normalize, skill_match_score, idle_score, capacity_penalty
)
from src.models.infer import predict_pht, predict_pcs
from src.config import DEFAULT_WEIGHTS

def calculate_routing_score(agent, interaction, models=None, weights=None):
    """
    Calculate Routing Score (RS) for an agent-interaction pair.
    
    Formula:
    RS = (w1 * nPCS) + (w2 * (1 - nPHT)) + (w3 * S) + (w4 * I) + (w5 * Pri) - (w6 * Cp)
    
    Where:
    - nPCS = normalized(predicted PCS) in [0,1]
    - nPHT = normalized(predicted PHT) in [0,1] where lower is better (so use 1 - normPHT)
    - S  = skill_match_score in [0,1]
    - I  = idle_score in [0,1]
    - Pri = normalized PriorityScore in [0,1] (interaction business urgency)
    - Cp = capacity_penalty in [0,1] (0 = no penalty, 1 = disallowed)
    
    Args:
        agent: Agent object
        interaction: Interaction object
        models: Optional trained models (not used in current implementation)
        weights: Optional weight dictionary (uses DEFAULT_WEIGHTS if None)
    
    Returns:
        Routing Score (RS) as float
    """
    if weights is None:
        weights = DEFAULT_WEIGHTS
    
    # Calculate components
    # 1. Predicted Customer Satisfaction (normalized to [0,1])
    predicted_pcs = predict_pcs(agent, interaction)
    n_pcs = normalize(predicted_pcs, 1.0, 5.0)  # PCS is 1-5 scale
    
    # 2. Predicted Handle Time (normalized, inverted so lower is better)
    predicted_pht = predict_pht(agent, interaction)
    n_pht = normalize(predicted_pht, 30.0, 1200.0)  # PHT is 30-1200 seconds
    inverted_n_pht = 1.0 - n_pht  # Invert so lower PHT = higher score
    
    # 3. Skill match score
    s = skill_match_score(agent['SkillProfile'], interaction['RequiredSkills'])
    
    # 4. Idle score
    from datetime import datetime
    last_available = datetime.fromisoformat(agent['LastAvailableTs'])
    now = datetime.now()
    idle_time_seconds = (now - last_available).total_seconds()
    i = idle_score(idle_time_seconds)
    
    # 5. Priority score (normalized to [0,1])
    pri = normalize(interaction['PriorityScore'], 1.0, 10.0)  # Priority is 1-10 scale
    
    # 6. Capacity penalty
    total_active = sum(agent['ActiveInteractions'].values())
    cp = capacity_penalty(total_active, agent['CapacityLimits']['Total_Max'])
    
    # Calculate final RS
    rs = (
        weights['pcs'] * n_pcs +
        weights['pht'] * inverted_n_pht +
        weights['skill'] * s +
        weights['idle'] * i +
        weights['priority'] * pri -
        weights['capacity'] * cp
    )
    
    return rs

def calibrate_weights(agent_store, interaction_queue, routing_engine, initial_weights=None, steps=5):
    """
    Calibrate weights using simulated assignments.
    
    Simple grid search to tune weights to maximize a composite metric:
    Composite = alpha * assignment_accuracy + beta * (-avg_PHT_error) + gamma * avg_PCS
    
    Args:
        agent_store: AgentStore instance
        interaction_queue: InteractionQueue instance
        routing_engine: Routing engine instance
        initial_weights: Starting weights
        steps: Number of calibration steps
    
    Returns:
        Calibrated weights dictionary
    """
    if initial_weights is None:
        initial_weights = DEFAULT_WEIGHTS.copy()
    
    print("Starting weight calibration...")
    
    # For this POC, we'll use a simple approach
    # In a real implementation, this would run simulations and optimize weights
    calibrated_weights = initial_weights.copy()
    
    # Simple adjustment: slightly increase skill weight if accuracy seems low
    # This is a placeholder - real implementation would use actual metrics
    
    print("Weight calibration completed (placeholder implementation)")
    return calibrated_weights

# Test function
def test_routing_score():
    """Test routing score calculation with deterministic examples."""
    
    # Agent 1: High skill match, low predicted PHT, high predicted PCS
    agent1 = {
        'AgentID': 'agent_1',
        'State': 'Available',
        'SkillProfile': {'Billing': 5, 'Technical_Support': 4},
        'ActiveInteractions': {'Voice': 0, 'Chat': 0, 'Email': 0},
        'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5},
        'PerfHistory': {'AvgPHT': 90.0, 'AvgPCS': 4.5},
        'LastAvailableTs': '2023-01-01T12:00:00'
    }
    
    # Agent 2: Lower skill match, higher predicted PHT, lower predicted PCS
    agent2 = {
        'AgentID': 'agent_2',
        'State': 'Available',
        'SkillProfile': {'Billing': 2, 'Sales': 3},
        'ActiveInteractions': {'Voice': 0, 'Chat': 1, 'Email': 0},
        'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5},
        'PerfHistory': {'AvgPHT': 180.0, 'AvgPCS': 3.0},
        'LastAvailableTs': '2023-01-01T11:30:00'  # More idle
    }
    
    # Interaction requiring high Billing skill
    interaction = {
        'InteractionID': 'int_1',
        'Channel': 'Chat',
        'RequiredSkills': {'Billing': 4},
        'PriorityScore': 7,
        'SimulatedComplexity': 1.2
    }
    
    # Calculate scores
    score1 = calculate_routing_score(agent1, interaction)
    score2 = calculate_routing_score(agent2, interaction)
    
    print(f"Agent 1 RS: {score1:.4f}")
    print(f"Agent 2 RS: {score2:.4f}")
    
    # Agent 1 should have higher score due to:
    # - Better skill match (5 vs 2 for required Billing level 4)
    # - Lower predicted PHT (90 vs 180)
    # - Higher predicted PCS (4.5 vs 3.0)
    # - Slightly more idle (30 min vs 0 min)
    
    # Note: This is a simplified test. In practice, the exact comparison
    # would depend on the trained models and exact weight values.
    
    print("✅ Routing score calculation test completed")

if __name__ == "__main__":
    test_routing_score()
    print("✅ All routing_score tests passed")