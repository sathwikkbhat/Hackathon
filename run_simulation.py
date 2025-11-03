import random
import time
from typing import List
from routing_engine import RoutingEngine
from models.data_models import Agent, Interaction, ChannelType, Skill

def create_sample_agents(num_agents: int = 10) -> List[Agent]:
    """Create sample agents for testing"""
    skills = [
        Skill("billing", "Billing"),
        Skill("technical", "Technical Support"),
        Skill("sales", "Sales"),
        Skill("returns", "Returns"),
        Skill("complaints", "Complaints")
    ]
    
    agents = []
    for i in range(num_agents):
        # Randomly assign skills to agents (1-4 skills each)
        num_skills = random.randint(1, 4)
        agent_skills = random.sample(skills, min(num_skills, len(skills)))
        
        agent = Agent(
            id=f"agent_{i}",
            name=f"Agent {i}",
            skills=agent_skills,
            voice_max=random.randint(1, 2),
            chat_max=random.randint(2, 5),
            total_max=random.randint(4, 7)
        )
        agents.append(agent)
    
    return agents

def create_sample_interactions(num_interactions: int = 20) -> List[Interaction]:
    """Create sample interactions for testing"""
    skills = [
        Skill("billing", "Billing"),
        Skill("technical", "Technical Support"),
        Skill("sales", "Sales"),
        Skill("returns", "Returns"),
        Skill("complaints", "Complaints")
    ]
    
    interactions = []
    channel_types = [ChannelType.VOICE, ChannelType.CHAT]
    
    for i in range(num_interactions):
        # Randomly select channel type
        channel_type = random.choice(channel_types)
        
        # Randomly assign required skills (0-2 skills)
        num_skills = random.randint(0, 2)
        required_skills = random.sample(skills, min(num_skills, len(skills))) if num_skills > 0 else []
        
        interaction = Interaction(
            id=f"interaction_{i}",
            channel_type=channel_type,
            required_skills=required_skills,
            customer_id=f"customer_{i}"
        )
        interactions.append(interaction)
    
    return interactions

def run_simulation():
    """Run the routing simulation"""
    print("Starting SQRS - Smart Queue Routing System Simulation")
    print("=" * 50)
    
    # Train models first
    print("Training ML models...")
    try:
        from train_models import train_and_save_models
        train_and_save_models()
        print("ML models trained successfully!\n")
    except Exception as e:
        print(f"Warning: Could not train models: {e}")
        print("Using fallback calculation methods...\n")
    
    # Create routing engine
    engine = RoutingEngine()
    
    # Create sample agents
    agents = create_sample_agents(15)
    for agent in agents:
        engine.add_agent(agent)
    
    print(f"Created {len(agents)} agents")
    
    # Create sample interactions
    interactions = create_sample_interactions(30)
    print(f"Created {len(interactions)} interactions\n")
    
    # Route interactions
    routed_count = 0
    total_routing_time = 0.0
    
    for interaction in interactions:
        start_time = time.time()
        assigned_agent_id = engine.route_interaction(interaction)
        end_time = time.time()
        
        routing_time = (end_time - start_time) * 1000  # Convert to milliseconds
        total_routing_time += routing_time
        
        if assigned_agent_id:
            routed_count += 1
            agent = engine.get_agent_by_id(assigned_agent_id)
            if agent:  # Check if agent is not None
                print(f"Routed {interaction.id} ({interaction.channel_type.value}) to {agent.name} "
                      f"in {routing_time:.2f}ms | "
                      f"PHT: {interaction.predicted_handle_time:.1f}s | "
                      f"PCS: {interaction.predicted_satisfaction:.2f}")
            else:
                print(f"Routed {interaction.id} ({interaction.channel_type.value}) to agent {assigned_agent_id} "
                      f"in {routing_time:.2f}ms | "
                      f"PHT: {interaction.predicted_handle_time:.1f}s | "
                      f"PCS: {interaction.predicted_satisfaction:.2f}")
        else:
            print(f"No agent available for {interaction.id} ({interaction.channel_type.value}) "
                  f"(required skills: {[s.name for s in interaction.required_skills]})")
    
    print("\n" + "=" * 50)
    print("Simulation Results:")
    print(f"Total interactions: {len(interactions)}")
    print(f"Successfully routed: {routed_count}")
    print(f"Routing success rate: {routed_count/len(interactions)*100:.1f}%")
    print(f"Average routing time: {total_routing_time/len(interactions):.2f}ms")
    
    # Show agent workloads
    print("\nAgent Workloads:")
    for agent in agents:
        total_capacity = agent.voice_capacity + agent.chat_capacity
        print(f"{agent.name}: {total_capacity}/{agent.total_max} interactions "
              f"(V:{agent.voice_capacity}/{agent.voice_max}, "
              f"C:{agent.chat_capacity}/{agent.chat_max})")

if __name__ == "__main__":
    run_simulation()