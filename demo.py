#!/usr/bin/env python3
"""
Simple demo script showing how to use the SQRS system programmatically.
"""

from routing_engine import RoutingEngine
from models.data_models import Agent, Skill, ChannelType, Interaction

def demo_basic_routing():
    """Demonstrate basic routing functionality"""
    print("=== SQRS Basic Routing Demo ===\n")
    
    # Create routing engine
    engine = RoutingEngine()
    
    # Create sample agents
    billing_skill = Skill("billing", "Billing")
    tech_skill = Skill("technical", "Technical Support")
    sales_skill = Skill("sales", "Sales")
    
    # Agent 1: Billing specialist
    agent1 = Agent(
        id="agent_billing",
        name="Billing Specialist",
        skills=[billing_skill],
        voice_max=1,
        chat_max=3
    )
    
    # Agent 2: Technical support specialist
    agent2 = Agent(
        id="agent_tech",
        name="Tech Support Specialist",
        skills=[tech_skill],
        voice_max=1,
        chat_max=3
    )
    
    # Agent 3: Generalist
    agent3 = Agent(
        id="agent_general",
        name="Generalist Agent",
        skills=[billing_skill, tech_skill, sales_skill],
        voice_max=1,
        chat_max=3
    )
    
    # Add agents to engine
    for agent in [agent1, agent2, agent3]:
        engine.add_agent(agent)
        print(f"Added {agent.name} with skills: {[s.name for s in agent.skills]}")
    
    print("\n--- Routing Scenarios ---\n")
    
    # Scenario 1: Billing inquiry (should go to billing specialist)
    print("Scenario 1: Billing inquiry")
    billing_interaction = Interaction(
        id="int_billing_1",
        channel_type=ChannelType.CHAT,
        required_skills=[billing_skill],
        customer_id="customer_1"
    )
    
    assigned_agent_id = engine.route_interaction(billing_interaction)
    if assigned_agent_id:
        agent = engine.get_agent_by_id(assigned_agent_id)
        if agent:  # Check if agent is not None
            print(f"  Assigned to: {agent.name}")
            print(f"  Predicted Handle Time: {billing_interaction.predicted_handle_time:.1f} seconds")
            print(f"  Predicted Satisfaction: {billing_interaction.predicted_satisfaction:.2f}")
        else:
            print(f"  Assigned to agent ID: {assigned_agent_id} (agent not found)")
    else:
        print("  No agent available")
    
    print()
    
    # Scenario 2: Technical support (should go to tech specialist)
    print("Scenario 2: Technical support inquiry")
    tech_interaction = Interaction(
        id="int_tech_1",
        channel_type=ChannelType.VOICE,
        required_skills=[tech_skill],
        customer_id="customer_2"
    )
    
    assigned_agent_id = engine.route_interaction(tech_interaction)
    if assigned_agent_id:
        agent = engine.get_agent_by_id(assigned_agent_id)
        if agent:  # Check if agent is not None
            print(f"  Assigned to: {agent.name}")
            print(f"  Predicted Handle Time: {tech_interaction.predicted_handle_time:.1f} seconds")
            print(f"  Predicted Satisfaction: {tech_interaction.predicted_satisfaction:.2f}")
        else:
            print(f"  Assigned to agent ID: {assigned_agent_id} (agent not found)")
    else:
        print("  No agent available")
    
    print()
    
    # Scenario 3: Sales inquiry (should go to generalist)
    print("Scenario 3: Sales inquiry")
    sales_interaction = Interaction(
        id="int_sales_1",
        channel_type=ChannelType.CHAT,
        required_skills=[sales_skill],
        customer_id="customer_3"
    )
    
    assigned_agent_id = engine.route_interaction(sales_interaction)
    if assigned_agent_id:
        agent = engine.get_agent_by_id(assigned_agent_id)
        if agent:  # Check if agent is not None
            print(f"  Assigned to: {agent.name}")
            print(f"  Predicted Handle Time: {sales_interaction.predicted_handle_time:.1f} seconds")
            print(f"  Predicted Satisfaction: {sales_interaction.predicted_satisfaction:.2f}")
        else:
            print(f"  Assigned to agent ID: {assigned_agent_id} (agent not found)")
    else:
        print("  No agent available")
    
    print("\n--- Final Agent Workloads ---")
    for agent in engine.agents:
        total_capacity = agent.voice_capacity + agent.chat_capacity
        print(f"{agent.name}: {total_capacity}/{agent.total_max} interactions")

if __name__ == "__main__":
    demo_basic_routing()