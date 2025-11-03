"""
Data layer for the SQRS system.
Provides in-memory storage and fast access patterns for agents and interactions.
"""

import json
import heapq
from collections import defaultdict
from threading import Lock

class AgentStore:
    """In-memory store for agents with fast lookup by ID."""
    
    def __init__(self):
        self._agents = {}  # AgentID -> Agent object
        self._locks = {}   # AgentID -> Lock for concurrency
        self._skill_index = defaultdict(set)  # skill -> set(agentIDs)
        self._state_index = defaultdict(set)  # state -> set(agentIDs)
        self._available_agents = set()        # set of available agentIDs
    
    def load_agents(self, jsonfile):
        """Load agents from JSON file."""
        with open(jsonfile, 'r') as f:
            agents = json.load(f)
        
        for agent in agents:
            self.add_agent(agent)
    
    def add_agent(self, agent):
        """Add an agent to the store."""
        agent_id = agent['AgentID']
        self._agents[agent_id] = agent
        
        # Initialize lock for this agent
        self._locks[agent_id] = Lock()
        
        # Update indices
        # Skill index
        for skill in agent['SkillProfile']:
            self._skill_index[skill].add(agent_id)
        
        # State index
        state = agent['State']
        self._state_index[state].add(agent_id)
        
        # Available agents
        if state == 'Available':
            self._available_agents.add(agent_id)
    
    def get_agent(self, agent_id):
        """Get agent by ID."""
        return self._agents.get(agent_id)
    
    def update_agent_state(self, agent_id, updates):
        """Update agent state and related indices."""
        if agent_id not in self._agents:
            return False
        
        agent = self._agents[agent_id]
        
        # Update fields
        for key, value in updates.items():
            if key in agent:
                agent[key] = value
        
        # Update indices if state changed
        if 'State' in updates:
            # Remove from old state index
            for state_set in self._state_index.values():
                state_set.discard(agent_id)
            
            # Add to new state index
            new_state = updates['State']
            self._state_index[new_state].add(agent_id)
            
            # Update available agents set
            if new_state == 'Available':
                self._available_agents.add(agent_id)
            else:
                self._available_agents.discard(agent_id)
        
        return True
    
    def get_agents_by_skill(self, required_skills):
        """Get candidate agent IDs based on required skills."""
        if not required_skills:
            return set(self._agents.keys())
        
        # Start with agents that have the first required skill
        skill_names = list(required_skills.keys())
        if not skill_names:
            return set(self._agents.keys())
        
        candidate_ids = self._skill_index.get(skill_names[0], set()).copy()
        
        # Intersect with agents that have all other required skills
        for skill_name in skill_names[1:]:
            candidate_ids &= self._skill_index.get(skill_name, set())
        
        return candidate_ids
    
    def get_available_agents(self):
        """Get set of available agent IDs."""
        return self._available_agents.copy()

class InteractionQueue:
    """Priority queue for interactions, per channel."""
    
    def __init__(self):
        self._queues = defaultdict(list)  # channel -> priority queue
        self._interaction_map = {}        # interactionID -> interaction
    
    def load_interactions(self, jsonfile):
        """Load interactions from JSON file."""
        with open(jsonfile, 'r') as f:
            interactions = json.load(f)
        
        for interaction in interactions:
            self.add_interaction(interaction)
    
    def add_interaction(self, interaction):
        """Add interaction to queue."""
        # Priority queue is max-heap, so we negate priority for heapq (min-heap)
        priority = -interaction['PriorityScore']
        channel = interaction['Channel']
        interaction_id = interaction['InteractionID']
        
        heapq.heappush(self._queues[channel], (priority, interaction_id))
        self._interaction_map[interaction_id] = interaction
    
    def get_next_interaction(self, channel):
        """Get next interaction from queue for given channel."""
        if not self._queues[channel]:
            return None
        
        priority, interaction_id = heapq.heappop(self._queues[channel])
        interaction = self._interaction_map.pop(interaction_id, None)
        return interaction
    
    def peek_next_interaction(self, channel):
        """Peek at next interaction without removing it."""
        if not self._queues[channel]:
            return None
        
        priority, interaction_id = self._queues[channel][0]
        return self._interaction_map.get(interaction_id)
    
    def get_queue_size(self, channel):
        """Get size of queue for given channel."""
        return len(self._queues[channel])

def atomic_reserve_interaction(agent_store, agent_id, interaction):
    """
    Atomically reserve an interaction for an agent.
    Checks capacity and updates counters if possible.
    Returns True if successful, False otherwise.
    """
    if agent_id not in agent_store._agents:
        return False
    
    agent = agent_store._agents[agent_id]
    
    # Acquire lock for this agent
    with agent_store._locks[agent_id]:
        # Check if agent is available
        if agent['State'] != 'Available':
            return False
        
        channel = interaction['Channel']
        capacity_limits = agent['CapacityLimits']
        active_interactions = agent['ActiveInteractions']
        
        # Check capacity limits
        if channel == 'Voice':
            if active_interactions['Voice'] >= capacity_limits['Voice_Max']:
                return False
        elif channel == 'Chat':
            if active_interactions['Chat'] >= capacity_limits['Chat_Max']:
                return False
        
        # Check total capacity
        total_active = sum(active_interactions.values())
        if total_active >= capacity_limits['Total_Max']:
            return False
        
        # Update counters
        active_interactions[channel] += 1
        
        # If voice interaction and now has voice, set state to Busy
        if channel == 'Voice' and active_interactions['Voice'] > 0:
            agent['State'] = 'Busy'
            # Update indices
            agent_store._state_index['Available'].discard(agent_id)
            agent_store._state_index['Busy'].add(agent_id)
            agent_store._available_agents.discard(agent_id)
        
        return True

# Test functions
def test_agent_lookup_performance():
    """Test that agent lookup is O(1)."""
    store = AgentStore()
    
    # Add sample agents
    agents = []
    for i in range(1000):
        agent = {
            'AgentID': f'agent_{i}',
            'State': 'Available',
            'SkillProfile': {'Billing': 3, 'Technical_Support': 4},
            'ActiveInteractions': {'Voice': 0, 'Chat': 0, 'Email': 0},
            'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5},
            'PerfHistory': {'AvgPHT': 120.0, 'AvgPCS': 4.0},
            'LastAvailableTs': '2023-01-01T00:00:00'
        }
        agents.append(agent)
        store.add_agent(agent)
    
    import time
    start = time.time()
    for i in range(1000):
        agent = store.get_agent(f'agent_{i}')
        assert agent is not None
    end = time.time()
    
    print(f"O(1) lookup test: {end - start:.4f} seconds for 1000 lookups")
    return end - start < 0.1  # Should be very fast

def test_get_agents_by_skill():
    """Test get_agents_by_skill function."""
    store = AgentStore()
    
    # Add agents with different skills
    agent1 = {
        'AgentID': 'agent_1',
        'State': 'Available',
        'SkillProfile': {'Billing': 3, 'Technical_Support': 4, 'Sales': 2},
        'ActiveInteractions': {'Voice': 0, 'Chat': 0, 'Email': 0},
        'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5},
        'PerfHistory': {'AvgPHT': 120.0, 'AvgPCS': 4.0},
        'LastAvailableTs': '2023-01-01T00:00:00'
    }
    
    agent2 = {
        'AgentID': 'agent_2',
        'State': 'Available',
        'SkillProfile': {'Billing': 5, 'Returns': 3},
        'ActiveInteractions': {'Voice': 0, 'Chat': 0, 'Email': 0},
        'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5},
        'PerfHistory': {'AvgPHT': 150.0, 'AvgPCS': 3.5},
        'LastAvailableTs': '2023-01-01T00:00:00'
    }
    
    store.add_agent(agent1)
    store.add_agent(agent2)
    
    # Test skill-based lookup
    candidates = store.get_agents_by_skill({'Billing': 3})
    assert len(candidates) == 2
    assert 'agent_1' in candidates
    assert 'agent_2' in candidates
    
    candidates = store.get_agents_by_skill({'Technical_Support': 3})
    assert len(candidates) == 1
    assert 'agent_1' in candidates
    
    candidates = store.get_agents_by_skill({'Sales': 1, 'Returns': 1})
    assert len(candidates) == 0  # No agent has both skills
    
    print("✅ get_agents_by_skill tests passed")

def test_atomic_reserve_interaction():
    """Test atomic reservation function."""
    store = AgentStore()
    
    agent = {
        'AgentID': 'agent_1',
        'State': 'Available',
        'SkillProfile': {'Billing': 3},
        'ActiveInteractions': {'Voice': 0, 'Chat': 0, 'Email': 0},
        'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5},
        'PerfHistory': {'AvgPHT': 120.0, 'AvgPCS': 4.0},
        'LastAvailableTs': '2023-01-01T00:00:00'
    }
    
    store.add_agent(agent)
    
    interaction = {
        'InteractionID': 'int_1',
        'Channel': 'Voice',
        'RequiredSkills': {'Billing': 2},
        'PriorityScore': 5,
        'SimulatedComplexity': 1.0
    }
    
    # First reservation should succeed
    result = atomic_reserve_interaction(store, 'agent_1', interaction)
    assert result == True
    
    # Check that counters were updated
    updated_agent = store.get_agent('agent_1')
    if updated_agent is not None:  # Check for None
        assert updated_agent['ActiveInteractions']['Voice'] == 1
        assert updated_agent['State'] == 'Busy'
    else:
        assert False, "Agent should not be None"
    
    # Second reservation should fail (voice capacity full)
    result = atomic_reserve_interaction(store, 'agent_1', interaction)
    assert result == False
    
    print("✅ atomic_reserve_interaction tests passed")

if __name__ == "__main__":
    # Run tests
    test_agent_lookup_performance()
    test_get_agents_by_skill()
    test_atomic_reserve_interaction()
    print("✅ All data_layer tests passed")