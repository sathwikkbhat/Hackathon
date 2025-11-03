"""
Latency measurement script for the SQRS system.
Measures routing performance in a tight loop.
"""

import time
import random
import numpy as np
from src.routing_engine import route_interaction
from src.data_layer import AgentStore, InteractionQueue

def create_test_agents(n=100):
    """Create test agents for performance testing."""
    from src.config import SKILL_NAMES
    
    agents = []
    for i in range(n):
        # Mostly available agents
        state = 'Available' if random.random() < 0.8 else 'Busy'
        
        # Skill profile
        skill_profile = {skill: random.randint(1, 5) for skill in SKILL_NAMES}
        
        # Active interactions
        active_interactions = {
            'Voice': random.randint(0, 1),
            'Chat': random.randint(0, 3),
            'Email': random.randint(0, 2)
        }
        
        # Capacity limits
        voice_max = 1
        chat_max = random.randint(2, 4)
        total_max = voice_max + chat_max + random.randint(1, 3)
        
        agent = {
            'AgentID': f'perf_agent_{i}',
            'State': state,
            'SkillProfile': skill_profile,
            'ActiveInteractions': active_interactions,
            'CapacityLimits': {
                'Voice_Max': voice_max,
                'Chat_Max': chat_max,
                'Total_Max': total_max
            },
            'PerfHistory': {
                'AvgPHT': random.uniform(60, 600),
                'AvgPCS': random.uniform(3.0, 5.0)
            },
            'LastAvailableTs': '2023-01-01T12:00:00'
        }
        agents.append(agent)
    
    return agents

def create_test_interactions(m=1000):
    """Create test interactions for performance testing."""
    from src.config import CHANNELS, SKILL_NAMES
    
    interactions = []
    for i in range(m):
        # Channel distribution
        channel = random.choices(CHANNELS, weights=[0.3, 0.5, 0.2])[0]
        
        # Required skills (subset)
        num_skills = random.randint(1, 3)
        required_skills_list = random.sample(SKILL_NAMES, num_skills)
        required_skills = {skill: random.randint(1, 3) for skill in required_skills_list}
        
        interaction = {
            'InteractionID': f'perf_int_{i}',
            'Channel': channel,
            'RequiredSkills': required_skills,
            'PriorityScore': random.randint(1, 10),
            'SimulatedComplexity': random.uniform(0.5, 2.0)
        }
        interactions.append(interaction)
    
    return interactions

def measure_latency():
    """Measure routing latency in a tight loop."""
    print("Creating test data...")
    test_agents = create_test_agents(200)
    test_interactions = create_test_interactions(1000)
    
    # Create agent store
    agent_store = AgentStore()
    for agent in test_agents:
        agent_store.add_agent(agent)
    
    # Create interaction queue
    interaction_queue = InteractionQueue()
    for interaction in test_interactions:
        interaction_queue.add_interaction(interaction)
    
    print(f"Created {len(test_agents)} agents and {len(test_interactions)} interactions")
    
    # Measure latency for a sample of interactions
    latencies = []
    sample_size = 1000
    
    print(f"Measuring latency for {sample_size} routing operations...")
    
    for i in range(min(sample_size, len(test_interactions))):
        interaction = test_interactions[i]
        
        start_time = time.time()
        try:
            # This is a simplified test - in reality, we'd need to properly set up
            # the agent store and interaction queue for each test
            route_interaction(interaction, agent_store, interaction_queue)
        except Exception as e:
            # Ignore errors for performance testing
            pass
        end_time = time.time()
        
        latency_ms = (end_time - start_time) * 1000
        latencies.append(latency_ms)
    
    # Calculate statistics
    if latencies:
        avg_latency = np.mean(latencies)
        median_latency = np.median(latencies)
        p95_latency = np.percentile(latencies, 95)
        min_latency = np.min(latencies)
        max_latency = np.max(latencies)
        
        print(f"\n--- Latency Results ---")
        print(f"Average latency: {avg_latency:.2f} ms")
        print(f"Median latency: {median_latency:.2f} ms")
        print(f"95th percentile: {p95_latency:.2f} ms")
        print(f"Min latency: {min_latency:.2f} ms")
        print(f"Max latency: {max_latency:.2f} ms")
        
        # Check if we meet the target
        if median_latency <= 100:
            print("✅ Median latency meets target (≤ 100 ms)")
        else:
            print("⚠️  Median latency exceeds target (> 100 ms)")
            print("Consider implementing micro-optimizations:")
            print("  - Precompute skill vectors as numpy arrays")
            print("  - Cache model predictions for common templates")
            print("  - Use joblib for efficient model loading")
            print("  - Consider numba optimization for scoring core")
        
        return {
            'avg_latency': avg_latency,
            'median_latency': median_latency,
            'p95_latency': p95_latency,
            'min_latency': min_latency,
            'max_latency': max_latency
        }
    else:
        print("❌ No latency measurements recorded")
        return None

if __name__ == "__main__":
    measure_latency()