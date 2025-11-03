"""
Test routing correctness for the SQRS system.
Provides deterministic tests for routing logic.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data_layer import AgentStore
from src.routing_engine import route_interaction
from src.filter_engine import filter_candidates

def test_routing_correctness():
    """Test that routing chooses the expected best agent in a deterministic scenario."""
    
    # Create agent store with known agents
    agent_store = AgentStore()
    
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
    agent_store.add_agent(agent1)
    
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
    agent_store.add_agent(agent2)
    
    # Interaction requiring high Billing skill
    interaction = {
        'InteractionID': 'test_int_1',
        'Channel': 'Chat',
        'RequiredSkills': {'Billing': 4},
        'PriorityScore': 7,
        'SimulatedComplexity': 1.2
    }
    
    # Mock interaction queue (not used in this test)
    class MockInteractionQueue:
        pass
    
    interaction_queue = MockInteractionQueue()
    
    # Route the interaction
    agent_id, assignment_details = route_interaction(interaction, agent_store, interaction_queue)
    
    # Agent 1 should be chosen because:
    # - Better skill match (5 vs 2 for required Billing level 4)
    # - Lower predicted PHT (90 vs 180)
    # - Higher predicted PCS (4.5 vs 3.0)
    # - Slightly more idle (30 min vs 0 min)
    assert agent_id == 'agent_1', f"Expected agent_1, got {agent_id}"
    
    print("✅ Routing correctness test passed")
    if assignment_details is not None:
        print(f"Assigned to: {agent_id}")
        print(f"Routing score: {assignment_details['routing_score']:.4f}")
        print(f"Predicted PHT: {assignment_details['predicted_pht']:.2f} seconds")
        print(f"Predicted PCS: {assignment_details['predicted_pcs']:.2f}")
    else:
        print("No assignment details available")

def test_capacity_rules():
    """Test that capacity rules are properly enforced."""
    
    # Create agent store
    agent_store = AgentStore()
    
    # Agent at full capacity
    agent = {
        'AgentID': 'agent_full',
        'State': 'Available',
        'SkillProfile': {'Billing': 3},
        'ActiveInteractions': {'Voice': 0, 'Chat': 3, 'Email': 2},  # Total: 5 (at limit)
        'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5},
        'PerfHistory': {'AvgPHT': 120.0, 'AvgPCS': 4.0},
        'LastAvailableTs': '2023-01-01T12:00:00'
    }
    agent_store.add_agent(agent)
    
    # Interaction requiring Billing skill
    interaction = {
        'InteractionID': 'test_int_2',
        'Channel': 'Chat',  # Would exceed Chat_Max and Total_Max
        'RequiredSkills': {'Billing': 2},
        'PriorityScore': 5,
        'SimulatedComplexity': 1.0
    }
    
    # Mock interaction queue
    class MockInteractionQueue:
        pass
    
    interaction_queue = MockInteractionQueue()
    
    # Try to route the interaction
    agent_id, assignment_details = route_interaction(interaction, agent_store, interaction_queue)
    
    # Should not be assigned because agent is at capacity
    assert agent_id is None, f"Expected None (no assignment), got {agent_id}"
    
    print("✅ Capacity rules test passed")

if __name__ == "__main__":
    test_routing_correctness()
    test_capacity_rules()
    print("✅ All routing correctness tests passed")