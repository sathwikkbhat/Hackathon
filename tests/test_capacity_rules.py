"""
Test capacity rules for the SQRS system.
Ensures no agent exceeds capacity after assignments.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.data_layer import AgentStore
from src.routing_engine import route_interaction

def test_capacity_rules():
    """Test that no agent exceeds capacity after 100 assignments."""
    
    # Create agent store with a few agents
    agent_store = AgentStore()
    
    # Create 5 agents with reasonable capacities
    for i in range(5):
        agent = {
            'AgentID': f'agent_{i}',
            'State': 'Available',
            'SkillProfile': {'Billing': 3, 'Technical_Support': 3},
            'ActiveInteractions': {'Voice': 0, 'Chat': 0, 'Email': 0},
            'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5},
            'PerfHistory': {'AvgPHT': 120.0, 'AvgPCS': 4.0},
            'LastAvailableTs': '2023-01-01T12:00:00'
        }
        agent_store.add_agent(agent)
    
    # Mock interaction queue
    class MockInteractionQueue:
        pass
    
    interaction_queue = MockInteractionQueue()
    
    # Try to route 100 interactions
    violations = 0
    for i in range(100):
        # Create interaction requiring skills all agents have
        interaction = {
            'InteractionID': f'test_int_{i}',
            'Channel': 'Chat',  # Use chat to allow more interactions
            'RequiredSkills': {'Billing': 2},
            'PriorityScore': 5,
            'SimulatedComplexity': 1.0
        }
        
        # Route the interaction
        agent_id, assignment_details = route_interaction(interaction, agent_store, interaction_queue)
        
        # Check if any agent exceeded capacity
        for j in range(5):
            agent = agent_store.get_agent(f'agent_{j}')
            if agent is not None:
                total_active = sum(agent['ActiveInteractions'].values())
                if total_active > agent['CapacityLimits']['Total_Max']:
                    violations += 1
                    print(f"Violation: Agent agent_{j} has {total_active} interactions, limit is {agent['CapacityLimits']['Total_Max']}")
    
    # Should have no violations
    assert violations == 0, f"Found {violations} capacity violations"
    
    print("✅ Capacity rules test passed")
    print(f"Processed 100 interactions with 0 capacity violations")

if __name__ == "__main__":
    test_capacity_rules()
    print("✅ All capacity rules tests passed")