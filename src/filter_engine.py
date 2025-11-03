"""
Filter engine for the SQRS system.
Filters candidate agents based on capacity, blending rules, and skill requirements.
"""

def filter_candidates(interaction, agent_ids, agent_store):
    """
    Filter candidate agents based on capacity, blending rules, and skill requirements.
    
    Args:
        interaction: Interaction object to be assigned
        agent_ids: Set of candidate agent IDs
        agent_store: AgentStore instance
    
    Returns:
        Set of filtered agent IDs that can handle the interaction
    """
    filtered_agent_ids = set()
    
    for agent_id in agent_ids:
        agent = agent_store.get_agent(agent_id)
        if agent is None:
            continue
        
        # Rule 1: Check if agent is available
        if agent['State'] != 'Available':
            continue
        
        # Rule 1: Check capacity limits
        channel = interaction['Channel']
        capacity_limits = agent['CapacityLimits']
        active_interactions = agent['ActiveInteractions']
        
        if channel == 'Voice':
            if active_interactions['Voice'] >= capacity_limits['Voice_Max']:
                continue
        elif channel == 'Chat':
            if active_interactions['Chat'] >= capacity_limits['Chat_Max']:
                continue
        
        # Check total capacity
        total_active = sum(active_interactions.values())
        if total_active >= capacity_limits['Total_Max']:
            continue
        
        # Rule 2: Channel blending rule
        # If agent is on Voice and interaction is Chat, check if Chat capacity allows
        if (active_interactions['Voice'] > 0 and channel == 'Chat'):
            if (active_interactions['Chat'] >= capacity_limits['Chat_Max'] or 
                total_active >= capacity_limits['Total_Max']):
                continue
        
        # Rule 3: Skill minimums
        required_skills = interaction['RequiredSkills']
        skill_profile = agent['SkillProfile']
        
        skill_match = True
        for skill, required_level in required_skills.items():
            agent_level = skill_profile.get(skill, 0)
            if agent_level < required_level:
                skill_match = False
                break
        
        if not skill_match:
            continue
        
        # If all checks pass, add to filtered set
        filtered_agent_ids.add(agent_id)
    
    return filtered_agent_ids

# Test function
def test_filter_candidates():
    """Test filter_candidates with various scenarios."""
    
    # Mock agent store
    class MockAgentStore:
        def __init__(self):
            self.agents = {}
        
        def get_agent(self, agent_id):
            return self.agents.get(agent_id)
    
    # Create mock agents
    store = MockAgentStore()
    
    # Agent 1: Available with full capacity
    agent1 = {
        'AgentID': 'agent_1',
        'State': 'Available',
        'SkillProfile': {'Billing': 3, 'Technical_Support': 4},
        'ActiveInteractions': {'Voice': 0, 'Chat': 0, 'Email': 0},
        'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5}
    }
    store.agents['agent_1'] = agent1
    
    # Agent 2: On voice call (busy with voice)
    agent2 = {
        'AgentID': 'agent_2',
        'State': 'Available',
        'SkillProfile': {'Billing': 5, 'Technical_Support': 2},
        'ActiveInteractions': {'Voice': 1, 'Chat': 1, 'Email': 0},  # Voice busy
        'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5}
    }
    store.agents['agent_2'] = agent2
    
    # Agent 3: Full total capacity
    agent3 = {
        'AgentID': 'agent_3',
        'State': 'Available',
        'SkillProfile': {'Billing': 4, 'Returns': 3},
        'ActiveInteractions': {'Voice': 0, 'Chat': 3, 'Email': 2},  # Total full (0+3+2=5)
        'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5}
    }
    store.agents['agent_3'] = agent3
    
    # Agent 4: Missing required skill
    agent4 = {
        'AgentID': 'agent_4',
        'State': 'Available',
        'SkillProfile': {'Sales': 5},  # Missing Billing skill
        'ActiveInteractions': {'Voice': 0, 'Chat': 0, 'Email': 0},
        'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5}
    }
    store.agents['agent_4'] = agent4
    
    # Test interaction requiring Billing skill level 3
    interaction = {
        'InteractionID': 'int_1',
        'Channel': 'Chat',
        'RequiredSkills': {'Billing': 3},
        'PriorityScore': 5,
        'SimulatedComplexity': 1.0
    }
    
    # Test with all agents as candidates
    candidate_ids = {'agent_1', 'agent_2', 'agent_3', 'agent_4'}
    filtered_ids = filter_candidates(interaction, candidate_ids, store)
    
    # Only agent_1 should be valid:
    # - agent_1: Available, has skill, within capacity
    # - agent_2: Available and has skill, but on voice call. Can still handle chat if capacity allows
    # - agent_3: Available and has skill, but at total capacity limit
    # - agent_4: Available and within capacity, but missing required skill
    
    # Actually, agent_2 should also be valid since they're on voice but have chat capacity
    # They have 1 chat interaction, limit is 3, total is 3, limit is 5
    # So they can handle another chat interaction
    
    # Let's recheck the expected result:
    # - agent_1: Available, has skill, within capacity → VALID
    # - agent_2: Available, has skill, voice=1, chat=1, total=3, limits 1,3,5 → Can handle chat → VALID
    # - agent_3: Available, has skill, but total capacity full (3+2=5 >= 5) → INVALID
    # - agent_4: Available, within capacity, but lacks Billing skill → INVALID
    
    assert filtered_ids == {'agent_1', 'agent_2'}, f"Expected {{'agent_1', 'agent_2'}}, got {filtered_ids}"
    
    print("✅ filter_candidates test passed")

if __name__ == "__main__":
    test_filter_candidates()
    print("✅ All filter_engine tests passed")