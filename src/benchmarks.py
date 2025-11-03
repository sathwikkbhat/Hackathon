"""
Benchmarks for the SQRS system.
Provides multi-threaded simulation and performance measurement.
"""

import time
import random
import threading
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from src.data_layer import AgentStore, InteractionQueue
from src.routing_engine import route_interaction

def create_benchmark_agents(n=200):
    """Create benchmark agents."""
    from src.config import SKILL_NAMES, AGENT_STATES
    
    agents = []
    for i in range(n):
        # Mostly available agents
        state_weights = [0.7, 0.15, 0.1, 0.03, 0.02]
        state = random.choices(AGENT_STATES, weights=state_weights)[0]
        
        # Skill profile
        skill_profile = {skill: random.randint(1, 5) for skill in SKILL_NAMES}
        
        # Active interactions
        active_interactions = {'Voice': 0, 'Chat': 0, 'Email': 0}
        if state == 'Available' and random.random() < 0.3:
            active_interactions['Voice'] = random.randint(0, 1)
            active_interactions['Chat'] = random.randint(0, 2)
            active_interactions['Email'] = random.randint(0, 3)
        elif state == 'Busy':
            active_interactions['Voice'] = 1
            active_interactions['Chat'] = random.randint(0, 3)
            active_interactions['Email'] = random.randint(0, 5)
        
        # Capacity limits
        voice_max = 1
        chat_max = random.randint(2, 4)
        total_max = voice_max + chat_max + random.randint(1, 3)
        
        agent = {
            'AgentID': f'bench_agent_{i}',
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

def create_benchmark_interactions(m=1000):
    """Create benchmark interactions."""
    from src.config import CHANNELS, SKILL_NAMES
    
    interactions = []
    for i in range(m):
        # Channel distribution
        channel_weights = [0.3, 0.5, 0.2]
        channel = random.choices(CHANNELS, weights=channel_weights)[0]
        
        # Required skills
        num_skills = random.randint(1, 4)
        required_skills_list = random.sample(SKILL_NAMES, num_skills)
        required_skills = {skill: random.randint(1, 3) for skill in required_skills_list}
        
        interaction = {
            'InteractionID': f'bench_int_{i}',
            'Channel': channel,
            'RequiredSkills': required_skills,
            'PriorityScore': random.randint(1, 10),
            'SimulatedComplexity': random.uniform(0.5, 2.0)
        }
        interactions.append(interaction)
    
    return interactions

def run_multithreaded_benchmark(num_workers=10, interactions_per_worker=100):
    """
    Run multi-threaded benchmark to exercise race conditions.
    
    Args:
        num_workers: Number of concurrent worker threads
        interactions_per_worker: Interactions per worker
        
    Returns:
        Benchmark results
    """
    print(f"Running multi-threaded benchmark with {num_workers} workers, {interactions_per_worker} interactions each")
    
    # Create benchmark data
    bench_agents = create_benchmark_agents(200)
    bench_interactions = create_benchmark_interactions(num_workers * interactions_per_worker)
    
    # Create shared data structures
    agent_store = AgentStore()
    for agent in bench_agents:
        agent_store.add_agent(agent)
    
    interaction_queue = InteractionQueue()
    for interaction in bench_interactions:
        interaction_queue.add_interaction(interaction)
    
    # Metrics tracking
    total_assignments = 0
    total_latency = 0
    latencies = []
    lock = threading.Lock()
    
    def worker(worker_id):
        """Worker function for concurrent routing."""
        worker_assignments = 0
        worker_latencies = []
        
        # Get a slice of interactions for this worker
        start_idx = worker_id * interactions_per_worker
        end_idx = start_idx + interactions_per_worker
        worker_interactions = bench_interactions[start_idx:end_idx]
        
        for interaction in worker_interactions:
            route_start = time.time()
            
            # Route the interaction
            try:
                agent_id, assignment_details = route_interaction(interaction, agent_store, interaction_queue)
                if assignment_details is not None:
                    worker_assignments += 1
                    latency = assignment_details.get('routing_latency_ms', 0)
                    worker_latencies.append(latency)
            except Exception as e:
                print(f"Worker {worker_id} error: {e}")
                # Continue with other interactions
            
            route_end = time.time()
            total_latency_ms = (route_end - route_start) * 1000
            worker_latencies.append(total_latency_ms)
        
        # Update shared metrics
        with lock:
            nonlocal total_assignments, latencies, total_latency
            total_assignments += worker_assignments
            latencies.extend(worker_latencies)
            total_latency += sum(worker_latencies)
        
        return worker_assignments, worker_latencies
    
    # Run benchmark
    start_time = time.time()
    
    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        futures = [executor.submit(worker, i) for i in range(num_workers)]
        
        # Wait for completion
        for future in futures:
            future.result()
    
    end_time = time.time()
    total_time = end_time - start_time
    
    # Calculate metrics
    assignments_per_second = total_assignments / total_time if total_time > 0 else 0
    avg_latency = np.mean(latencies) if latencies else 0
    median_latency = np.median(latencies) if latencies else 0
    p95_latency = np.percentile(latencies, 95) if latencies else 0
    
    results = {
        'total_assignments': total_assignments,
        'total_time_seconds': total_time,
        'assignments_per_second': assignments_per_second,
        'average_latency_ms': avg_latency,
        'median_latency_ms': median_latency,
        'p95_latency_ms': p95_latency,
        'num_workers': num_workers,
        'interactions_per_worker': interactions_per_worker
    }
    
    print(f"\n--- Benchmark Results ---")
    print(f"Total assignments: {total_assignments}")
    print(f"Total time: {total_time:.2f} seconds")
    print(f"Assignments/sec: {assignments_per_second:.2f}")
    print(f"Average latency: {avg_latency:.2f} ms")
    print(f"Median latency: {median_latency:.2f} ms")
    print(f"95th percentile latency: {p95_latency:.2f} ms")
    
    # Check performance target
    if median_latency <= 100:
        print("✅ Median latency meets target (≤ 100 ms)")
    else:
        print("⚠️  Median latency exceeds target (> 100 ms)")
    
    return results

if __name__ == "__main__":
    # Run benchmark with default parameters
    results = run_multithreaded_benchmark(num_workers=5, interactions_per_worker=50)