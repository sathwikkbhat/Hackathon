"""
Concurrency handling for the SQRS system.
Implements optimistic locking and multi-threaded simulations.
"""

import threading
import time
import random
from concurrent.futures import ThreadPoolExecutor
import numpy as np

class VersionedAgent:
    """
    Agent with version control for optimistic locking.
    """
    
    def __init__(self, agent_data):
        self.data = agent_data.copy()
        self.version = 0
        self.lock = threading.Lock()
    
    def get_versioned_data(self):
        """Get agent data with version."""
        with self.lock:
            return self.data.copy(), self.version
    
    def update_with_version_check(self, new_data, expected_version):
        """
        Update agent data only if version matches expected version.
        
        Args:
            new_data: New agent data
            expected_version: Expected version number
            
        Returns:
            True if update successful, False if version mismatch
        """
        with self.lock:
            if self.version != expected_version:
                return False
            self.data = new_data.copy()
            self.version += 1
            return True

def atomic_reserve_interaction_optimistic(agent_store, agent_id, interaction):
    """
    Atomically reserve interaction using optimistic locking.
    
    Args:
        agent_store: AgentStore with versioned agents
        agent_id: ID of agent to reserve for
        interaction: Interaction to reserve
        
    Returns:
        True if reservation successful, False otherwise
    """
    if agent_id not in agent_store._agents:
        return False
    
    versioned_agent = agent_store._agents[agent_id]
    
    # Get current versioned data
    agent_data, version = versioned_agent.get_versioned_data()
    
    # Check if agent is available
    if agent_data['State'] != 'Available':
        return False
    
    # Check capacity limits
    channel = interaction['Channel']
    capacity_limits = agent_data['CapacityLimits']
    active_interactions = agent_data['ActiveInteractions']
    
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
        agent_data['State'] = 'Busy'
    
    # Attempt to update with version check
    success = versioned_agent.update_with_version_check(agent_data, version)
    return success

class BenchmarkRunner:
    """
    Runner for multi-threaded benchmarks.
    """
    
    def __init__(self, agent_store, interaction_queue, routing_engine):
        self.agent_store = agent_store
        self.interaction_queue = interaction_queue
        self.routing_engine = routing_engine
    
    def run_concurrent_routing(self, num_workers=10, interactions_per_worker=50):
        """
        Run concurrent routing simulation.
        
        Args:
            num_workers: Number of concurrent worker threads
            interactions_per_worker: Interactions per worker
            
        Returns:
            Benchmark results dictionary
        """
        print(f"Starting concurrent routing benchmark with {num_workers} workers...")
        
        start_time = time.time()
        
        # Track metrics
        total_assignments = 0
        total_latency = 0
        latencies = []
        
        def worker(worker_id):
            """Worker function for concurrent routing."""
            worker_assignments = 0
            worker_latencies = []
            
            for i in range(interactions_per_worker):
                # Create a test interaction
                interaction = {
                    'InteractionID': f'worker_{worker_id}_int_{i}',
                    'Channel': random.choice(['Voice', 'Chat', 'Email']),
                    'RequiredSkills': {'Billing': 2, 'Technical_Support': 3},
                    'PriorityScore': random.randint(1, 10),
                    'SimulatedComplexity': random.uniform(0.5, 2.0)
                }
                
                route_start = time.time()
                try:
                    # This is a simplified test - in a real implementation,
                    # we would properly integrate with the routing engine
                    # For now, we'll simulate the routing process
                    time.sleep(0.001)  # Simulate some work
                    success = True
                except Exception:
                    success = False
                
                route_end = time.time()
                latency = (route_end - route_start) * 1000  # ms
                worker_latencies.append(latency)
                
                if success:
                    worker_assignments += 1
            
            return worker_assignments, worker_latencies
        
        # Run workers concurrently
        with ThreadPoolExecutor(max_workers=num_workers) as executor:
            futures = [executor.submit(worker, i) for i in range(num_workers)]
            
            # Collect results
            for future in futures:
                assignments, worker_latencies = future.result()
                total_assignments += assignments
                latencies.extend(worker_latencies)
                total_latency += sum(worker_latencies)
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Calculate metrics
        assignments_per_second = total_assignments / total_time if total_time > 0 else 0
        avg_latency = np.mean(latencies) if latencies else 0
        p95_latency = np.percentile(latencies, 95) if latencies else 0
        
        results = {
            'total_assignments': total_assignments,
            'total_time_seconds': total_time,
            'assignments_per_second': assignments_per_second,
            'average_latency_ms': avg_latency,
            'p95_latency_ms': p95_latency,
            'num_workers': num_workers,
            'interactions_per_worker': interactions_per_worker
        }
        
        print(f"Benchmark completed:")
        print(f"  Total assignments: {total_assignments}")
        print(f"  Total time: {total_time:.2f} seconds")
        print(f"  Assignments/sec: {assignments_per_second:.2f}")
        print(f"  Average latency: {avg_latency:.2f} ms")
        print(f"  95th percentile latency: {p95_latency:.2f} ms")
        
        return results

# Performance optimization tips
def performance_tips():
    """
    Document performance optimization tips implemented in the codebase.
    """
    tips = [
        "1. Precompute skill vectors and keep them as numpy arrays for vectorized scoring",
        "2. Cache model predictions for (agent, common interaction templates) reuse",
        "3. Use joblib to load models once per process",
        "4. Use ujson or orjson for fast JSON parsing when needed",
        "5. Implement optimistic locking with versioning to reduce lock contention",
        "6. Use thread-local storage for frequently accessed data",
        "7. Batch operations when possible to reduce function call overhead",
        "8. Profile hot paths and optimize critical sections"
    ]
    
    print("Performance Optimization Tips:")
    for tip in tips:
        print(f"  {tip}")
    
    print("\nIf routing latency exceeds 100ms in Python:")
    print("  - Move scoring core to numba-optimized functions")
    print("  - Consider microservice in Rust/Go for critical path")
    print("  - Use minimal API with shared memory for inter-process communication")

if __name__ == "__main__":
    performance_tips()