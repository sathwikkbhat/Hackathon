"""
Simulated data generator for the SQRS system.
Generates agents and interactions with realistic distributions.
"""

import json
import random
import argparse
from datetime import datetime, timedelta
import numpy as np
from src.config import CHANNELS, SKILL_NAMES, AGENT_STATES

def generate_skill_profile():
    """Generate a skill profile for an agent with 10 skills at levels 1-5."""
    return {skill: random.randint(1, 5) for skill in SKILL_NAMES}

def generate_agent(agent_id):
    """Generate a single agent with realistic attributes."""
    # Agent state (mostly available, some busy, few offline)
    state_weights = [0.7, 0.15, 0.1, 0.03, 0.02]
    state = random.choices(AGENT_STATES, weights=state_weights)[0]
    
    # Skill profile
    skill_profile = generate_skill_profile()
    
    # Active interactions (based on state and capacity)
    active_interactions = {'Voice': 0, 'Chat': 0, 'Email': 0}
    if state == 'Available':
        # Available agents might have some interactions
        if random.random() < 0.3:  # 30% chance of having interactions
            active_interactions['Voice'] = random.randint(0, 1)
            active_interactions['Chat'] = random.randint(0, 2)
            active_interactions['Email'] = random.randint(0, 3)
    elif state == 'Busy':
        # Busy agents have interactions
        active_interactions['Voice'] = random.randint(1, 1)  # Always 1 for busy
        active_interactions['Chat'] = random.randint(0, 3)
        active_interactions['Email'] = random.randint(0, 5)
    
    # Capacity limits
    voice_max = 1  # Fixed as per requirements
    chat_max = random.randint(2, 4)  # 2-4 chat interactions
    total_max = voice_max + chat_max + random.randint(1, 3)  # Some buffer
    
    # Performance history (realistic ranges)
    avg_pht = random.uniform(60, 600)  # 1-10 minutes average handle time
    avg_pcs = random.uniform(3.0, 5.0)  # 3-5 star customer satisfaction
    
    # Last available timestamp (recent for available agents, older for busy/offline)
    if state == 'Available':
        # Available within last hour
        last_available_ts = (datetime.now() - timedelta(minutes=random.randint(0, 60))).isoformat()
    else:
        # Not available recently
        last_available_ts = (datetime.now() - timedelta(minutes=random.randint(60, 1440))).isoformat()
    
    return {
        'AgentID': agent_id,
        'State': state,
        'SkillProfile': skill_profile,
        'ActiveInteractions': active_interactions,
        'CapacityLimits': {
            'Voice_Max': voice_max,
            'Chat_Max': chat_max,
            'Total_Max': total_max
        },
        'PerfHistory': {
            'AvgPHT': round(avg_pht, 2),  # seconds
            'AvgPCS': round(avg_pcs, 2)   # 1-5 scale
        },
        'LastAvailableTs': last_available_ts
    }

def generate_interaction(interaction_id):
    """Generate a single interaction with realistic attributes."""
    # Channel distribution (voice less common than chat)
    channel_weights = [0.3, 0.5, 0.2]  # Voice, Chat, Email
    channel = random.choices(CHANNELS, weights=channel_weights)[0]
    
    # Required skills (subset of all skills)
    num_required_skills = random.randint(1, 4)
    required_skills_list = random.sample(SKILL_NAMES, num_required_skills)
    required_skills = {skill: random.randint(1, 3) for skill in required_skills_list}  # Lower required levels
    
    # Priority score (1-10, mostly mid-range)
    priority_score = random.randint(1, 10)
    
    # Simulated complexity (affects handle time)
    simulated_complexity = random.uniform(0.5, 2.0)
    
    return {
        'InteractionID': interaction_id,
        'Channel': channel,
        'RequiredSkills': required_skills,
        'PriorityScore': priority_score,
        'SimulatedComplexity': round(simulated_complexity, 2)
    }

def generate_agents(n):
    """Generate N agents."""
    return [generate_agent(f"agent_{i}") for i in range(n)]

def generate_interactions(m):
    """Generate M interactions."""
    return [generate_interaction(f"int_{i}") for i in range(m)]

def save_to_json(data, filename):
    """Save data to JSON file."""
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

def main():
    parser = argparse.ArgumentParser(description='Generate simulated agent and interaction data')
    parser.add_argument('--agents', type=int, default=100, help='Number of agents to generate')
    parser.add_argument('--interactions', type=int, default=50, help='Number of interactions to generate')
    
    args = parser.parse_args()
    
    print(f"Generating {args.agents} agents and {args.interactions} interactions...")
    
    # Generate data
    agents = generate_agents(args.agents)
    interactions = generate_interactions(args.interactions)
    
    # Save to files
    save_to_json(agents, 'sample_agents.json')
    save_to_json(interactions, 'sample_interactions.json')
    
    # Verification assertions
    assert len(agents) == args.agents, f"Expected {args.agents} agents, got {len(agents)}"
    assert len(interactions) == args.interactions, f"Expected {args.interactions} interactions, got {len(interactions)}"
    
    # Check that at least 90% of agents have 10 skills
    agents_with_full_skills = sum(1 for agent in agents if len(agent['SkillProfile']) == 10)
    assert agents_with_full_skills >= 0.9 * args.agents, f"Only {agents_with_full_skills} agents have full skills, need {0.9 * args.agents}"
    
    # Check that PHT values are realistic (30s-1200s)
    for agent in agents:
        pht = agent['PerfHistory']['AvgPHT']
        assert 30 <= pht <= 1200, f"PHT {pht} is outside realistic range [30, 1200]"
    
    print("All assertions passed!")
    print(f"Generated {len(agents)} agents and {len(interactions)} interactions")
    print(f"Saved to sample_agents.json and sample_interactions.json")
    
    # Print sample agent and interaction for verification
    print("\n--- Sample Agent ---")
    print(json.dumps(agents[0], indent=2))
    
    print("\n--- Sample Interaction ---")
    print(json.dumps(interactions[0], indent=2))

if __name__ == "__main__":
    main()