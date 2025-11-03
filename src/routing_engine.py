"""
Routing engine for the SQRS system.
Implements the main routing logic and assignment process.
"""

import time
import json
from src.data_layer import atomic_reserve_interaction
from src.filter_engine import filter_candidates
from src.routing_score import calculate_routing_score
from src.models.infer import predict_pht, predict_pcs

def route_interaction(interaction, agent_store, interaction_queue):
    """
    Route a single interaction to the best available agent.
    
    Args:
        interaction: Interaction object to route
        agent_store: AgentStore instance
        interaction_queue: InteractionQueue instance
    
    Returns:
        Tuple of (assigned_agent_id, assignment_details) or (None, None) if no agent available
    """
    start_time = time.time()
    
    # Step 1: Get candidate agents by skill
    required_skills = interaction['RequiredSkills']
    candidate_ids = agent_store.get_agents_by_skill(required_skills)
    
    # Step 2: Filter candidates based on capacity and other rules
    filtered_ids = filter_candidates(interaction, candidate_ids, agent_store)
    
    # Step 3: If no agents available, escalate to fallback queue
    if not filtered_ids:
        print(f"No suitable agents for interaction {interaction['InteractionID']}")
        return None, None
    
    # Step 4: Score all filtered agents
    agent_scores = []
    for agent_id in filtered_ids:
        agent = agent_store.get_agent(agent_id)
        if agent is None:
            continue
        
        # Calculate routing score
        rs = calculate_routing_score(agent, interaction)
        
        # Get predictions for logging
        predicted_pht = predict_pht(agent, interaction)
        predicted_pcs = predict_pcs(agent, interaction)
        
        agent_scores.append((agent_id, rs, predicted_pht, predicted_pcs))
    
    # Step 5: Sort by routing score (descending)
    agent_scores.sort(key=lambda x: x[1], reverse=True)
    
    # Step 6: Try to assign to best agents in order
    for agent_id, rs, predicted_pht, predicted_pcs in agent_scores:
        # Try to reserve interaction for this agent
        if atomic_reserve_interaction(agent_store, agent_id, interaction):
            # Successfully reserved - update agent state
            agent = agent_store.get_agent(agent_id)
            if agent is not None:
                # Update state if this was a voice interaction
                if interaction['Channel'] == 'Voice':
                    agent_store.update_agent_state(agent_id, {'State': 'Busy'})
            
            # Prepare assignment details
            assignment_details = {
                'agent_id': agent_id,
                'interaction_id': interaction['InteractionID'],
                'channel': interaction['Channel'],
                'routing_score': rs,
                'predicted_pht': predicted_pht,
                'predicted_pcs': predicted_pcs,
                'timestamp': time.time()
            }
            
            end_time = time.time()
            latency = (end_time - start_time) * 1000  # Convert to milliseconds
            assignment_details['routing_latency_ms'] = latency
            
            print(f"Assigned {interaction['InteractionID']} to {agent_id} (RS: {rs:.4f}, Latency: {latency:.2f}ms)")
            return agent_id, assignment_details
    
    # If we get here, all agents failed reservation (race conditions)
    print(f"Failed to assign interaction {interaction['InteractionID']} due to race conditions")
    return None, None

def route_batch(agent_store, interaction_queue, max_interactions=None):
    """
    Route a batch of interactions until queue is empty or max reached.
    
    Args:
        agent_store: AgentStore instance
        interaction_queue: InteractionQueue instance
        max_interactions: Maximum number of interactions to route (None for all)
    
    Returns:
        List of assignment details
    """
    assignments = []
    routed_count = 0
    
    # Get interactions from all channels
    channels = ['Voice', 'Chat', 'Email']
    
    for channel in channels:
        while interaction_queue.get_queue_size(channel) > 0:
            if max_interactions is not None and routed_count >= max_interactions:
                break
            
            interaction = interaction_queue.get_next_interaction(channel)
            if interaction is None:
                break
            
            agent_id, assignment_details = route_interaction(interaction, agent_store, interaction_queue)
            if assignment_details is not None:
                assignments.append(assignment_details)
                routed_count += 1
    
    return assignments

# CLI function
def main():
    """Main CLI function for simulation."""
    import argparse
    parser = argparse.ArgumentParser(description='Route interactions using SQRS')
    parser.add_argument('--simulate', type=int, default=50, help='Number of interactions to simulate')
    
    args = parser.parse_args()
    
    # Import here to avoid circular imports
    from src.data_layer import AgentStore, InteractionQueue
    
    # Load data
    print("Loading agents and interactions...")
    agent_store = AgentStore()
    agent_store.load_agents('sample_agents.json')
    
    interaction_queue = InteractionQueue()
    interaction_queue.load_interactions('sample_interactions.json')
    
    print(f"Loaded {len(agent_store._agents)} agents")
    print(f"Loaded {sum(len(q) for q in interaction_queue._queues.values())} interactions")
    
    # Route batch
    print(f"Routing {args.simulate} interactions...")
    assignments = route_batch(agent_store, interaction_queue, max_interactions=args.simulate)
    
    # Print summary
    print(f"\n--- Routing Summary ---")
    print(f"Routed {len(assignments)} interactions")
    
    # Count assignments per agent
    agent_counts = {}
    for assignment in assignments:
        agent_id = assignment['agent_id']
        agent_counts[agent_id] = agent_counts.get(agent_id, 0) + 1
    
    print(f"Assignments per agent:")
    for agent_id, count in sorted(agent_counts.items(), key=lambda x: x[1], reverse=True):
        print(f"  {agent_id}: {count}")
    
    # Calculate average latency
    if assignments:
        avg_latency = sum(a['routing_latency_ms'] for a in assignments) / len(assignments)
        print(f"Average routing latency: {avg_latency:.2f}ms")

if __name__ == "__main__":
    main()