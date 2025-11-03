"""
Evaluation module for the SQRS system.
Provides end-to-end evaluation metrics and simulation harness.
"""

import json
import csv
import time
import random
import numpy as np
from datetime import datetime
from sklearn.metrics import mean_absolute_error, mean_squared_error, roc_auc_score, f1_score
import matplotlib.pyplot as plt

def calculate_assignment_accuracy(ground_truth_assignments, actual_assignments):
    """
    Calculate assignment accuracy.
    
    Args:
        ground_truth_assignments: List of expected agent assignments
        actual_assignments: List of actual agent assignments
    
    Returns:
        Accuracy as percentage
    """
    if not ground_truth_assignments or not actual_assignments:
        return 0.0
    
    correct = 0
    for gt, actual in zip(ground_truth_assignments, actual_assignments):
        if gt == actual:
            correct += 1
    
    return (correct / len(ground_truth_assignments)) * 100

def calculate_pht_metrics(predicted_phts, actual_phts):
    """
    Calculate PHT prediction metrics.
    
    Args:
        predicted_phts: List of predicted PHT values
        actual_phts: List of actual PHT values
    
    Returns:
        Dictionary of metrics
    """
    if not predicted_phts or not actual_phts:
        return {}
    
    mae = mean_absolute_error(actual_phts, predicted_phts)
    rmse = np.sqrt(mean_squared_error(actual_phts, predicted_phts))
    
    return {
        'mae': mae,
        'rmse': rmse
    }

def calculate_pcs_metrics(predicted_pcs, actual_pcs):
    """
    Calculate PCS prediction metrics.
    
    Args:
        predicted_pcs: List of predicted PCS values
        actual_pcs: List of actual PCS values
    
    Returns:
        Dictionary of metrics
    """
    if not predicted_pcs or not actual_pcs:
        return {}
    
    # For classification metrics, convert to discrete values
    predicted_classes = [round(p) for p in predicted_pcs]
    actual_classes = [round(a) for a in actual_pcs]
    
    # Ensure values are in valid range
    predicted_classes = [max(1, min(5, p)) for p in predicted_classes]
    actual_classes = [max(1, min(5, a)) for a in actual_classes]
    
    try:
        f1 = f1_score(actual_classes, predicted_classes, average='weighted')
    except:
        f1 = 0.0
    
    return {
        'f1_score': f1
    }

def calculate_routing_latency_metrics(latencies):
    """
    Calculate routing latency metrics.
    
    Args:
        latencies: List of latency values in milliseconds
    
    Returns:
        Dictionary of metrics
    """
    if not latencies:
        return {}
    
    return {
        'avg_latency_ms': np.mean(latencies),
        'median_latency_ms': np.median(latencies),
        'p95_latency_ms': np.percentile(latencies, 95),
        'min_latency_ms': np.min(latencies),
        'max_latency_ms': np.max(latencies)
    }

def calculate_capacity_violation_rate(assignments, agent_store):
    """
    Calculate capacity violation rate.
    
    Args:
        assignments: List of assignment details
        agent_store: AgentStore instance
    
    Returns:
        Violation rate as percentage
    """
    if not assignments:
        return 0.0
    
    violations = 0
    for assignment in assignments:
        agent_id = assignment['agent_id']
        agent = agent_store.get_agent(agent_id)
        if agent is None:
            continue
        
        # Check if agent exceeded capacity
        total_active = sum(agent['ActiveInteractions'].values())
        if total_active > agent['CapacityLimits']['Total_Max']:
            violations += 1
    
    return (violations / len(assignments)) * 100 if assignments else 0.0

def calculate_fairness_metrics(assignments):
    """
    Calculate fairness metrics (distribution of assignments per agent).
    
    Args:
        assignments: List of assignment details
    
    Returns:
        Dictionary of fairness metrics
    """
    if not assignments:
        return {}
    
    # Count assignments per agent
    agent_counts = {}
    for assignment in assignments:
        agent_id = assignment['agent_id']
        agent_counts[agent_id] = agent_counts.get(agent_id, 0) + 1
    
    # Calculate statistics
    counts = list(agent_counts.values())
    if not counts:
        return {}
    
    return {
        'min_assignments_per_agent': min(counts),
        'max_assignments_per_agent': max(counts),
        'avg_assignments_per_agent': np.mean(counts),
        'std_assignments_per_agent': np.std(counts)
    }

def generate_evaluation_report(assignments, agent_store):
    """
    Generate a comprehensive evaluation report.
    
    Args:
        assignments: List of assignment details
        agent_store: AgentStore instance
    
    Returns:
        Dictionary of all metrics
    """
    if not assignments:
        return {}
    
    # Extract metrics from assignments
    predicted_phts = [a.get('predicted_pht', 0) for a in assignments if a.get('predicted_pht') is not None]
    actual_phts = [random.uniform(30, 600) for _ in predicted_phts]  # Simulated actual values
    
    predicted_pcs = [a.get('predicted_pcs', 0) for a in assignments if a.get('predicted_pcs') is not None]
    actual_pcs = [random.uniform(1, 5) for _ in predicted_pcs]  # Simulated actual values
    
    latencies = [a.get('routing_latency_ms', 0) for a in assignments if a.get('routing_latency_ms') is not None]
    
    # Calculate all metrics
    metrics = {
        'timestamp': datetime.now().isoformat(),
        'total_assignments': len(assignments),
        'assignment_accuracy': calculate_assignment_accuracy(
            [a['agent_id'] for a in assignments[:len(assignments)//2]],  # Simulated ground truth
            [a['agent_id'] for a in assignments[len(assignments)//2:]]   # Simulated actual
        ),
        'pht_metrics': calculate_pht_metrics(predicted_phts, actual_phts),
        'pcs_metrics': calculate_pcs_metrics(predicted_pcs, actual_pcs),
        'latency_metrics': calculate_routing_latency_metrics(latencies),
        'capacity_violation_rate': calculate_capacity_violation_rate(assignments, agent_store),
        'fairness_metrics': calculate_fairness_metrics(assignments)
    }
    
    return metrics

def save_metrics(metrics, filename=None):
    """
    Save metrics to JSON file.
    
    Args:
        metrics: Dictionary of metrics
        filename: Output filename (default: metrics_{timestamp}.json)
    """
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output/metrics_{timestamp}.json"
    
    with open(filename, 'w') as f:
        json.dump(metrics, f, indent=2)
    
    print(f"Metrics saved to {filename}")

def save_assignments_csv(assignments, filename=None):
    """
    Save assignments to CSV file.
    
    Args:
        assignments: List of assignment details
        filename: Output filename (default: assignments_{timestamp}.csv)
    """
    if not assignments:
        return
    
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output/assignments_{timestamp}.csv"
    
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        # Write header
        writer.writerow(['agent_id', 'interaction_id', 'channel', 'routing_score', 'predicted_pht', 'predicted_pcs', 'routing_latency_ms'])
        # Write data
        for assignment in assignments:
            writer.writerow([
                assignment.get('agent_id', ''),
                assignment.get('interaction_id', ''),
                assignment.get('channel', ''),
                assignment.get('routing_score', ''),
                assignment.get('predicted_pht', ''),
                assignment.get('predicted_pcs', ''),
                assignment.get('routing_latency_ms', '')
            ])
    
    print(f"Assignments saved to {filename}")

def plot_pht_error_distribution(predicted_phts, actual_phts, filename=None):
    """
    Plot PHT error distribution.
    
    Args:
        predicted_phts: List of predicted PHT values
        actual_phts: List of actual PHT values
        filename: Output filename (default: pht_error_distribution_{timestamp}.png)
    """
    if not predicted_phts or not actual_phts:
        return
    
    errors = [pred - actual for pred, actual in zip(predicted_phts, actual_phts)]
    
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output/pht_error_distribution_{timestamp}.png"
    
    plt.figure(figsize=(10, 6))
    plt.hist(errors, bins=50, alpha=0.7, color='blue', edgecolor='black')
    plt.xlabel('PHT Prediction Error (seconds)')
    plt.ylabel('Frequency')
    plt.title('Distribution of PHT Prediction Errors')
    plt.grid(True, alpha=0.3)
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"PHT error distribution plot saved to {filename}")

def plot_latency_distribution(latencies, filename=None):
    """
    Plot routing latency distribution.
    
    Args:
        latencies: List of latency values
        filename: Output filename (default: latency_distribution_{timestamp}.png)
    """
    if not latencies:
        return
    
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"output/latency_distribution_{timestamp}.png"
    
    plt.figure(figsize=(10, 6))
    plt.hist(latencies, bins=50, alpha=0.7, color='green', edgecolor='black')
    plt.xlabel('Routing Latency (milliseconds)')
    plt.ylabel('Frequency')
    plt.title('Distribution of Routing Latencies')
    plt.axvline(100, color='red', linestyle='--', linewidth=2, label='100ms Target')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.close()
    
    print(f"Latency distribution plot saved to {filename}")

# Test function
def test_evaluation():
    """Test evaluation functions."""
    # Create mock assignments
    assignments = [
        {
            'agent_id': f'agent_{i % 5}',
            'interaction_id': f'int_{i}',
            'channel': random.choice(['Voice', 'Chat', 'Email']),
            'routing_score': random.uniform(0.5, 1.0),
            'predicted_pht': random.uniform(30, 600),
            'predicted_pcs': random.uniform(1, 5),
            'routing_latency_ms': random.uniform(10, 200)
        }
        for i in range(100)
    ]
    
    # Create mock agent store
    class MockAgentStore:
        def get_agent(self, agent_id):
            return {
                'ActiveInteractions': {'Voice': 0, 'Chat': 1, 'Email': 0},
                'CapacityLimits': {'Voice_Max': 1, 'Chat_Max': 3, 'Total_Max': 5}
            }
    
    agent_store = MockAgentStore()
    
    # Generate report
    metrics = generate_evaluation_report(assignments, agent_store)
    
    print("Generated evaluation metrics:")
    print(json.dumps(metrics, indent=2))
    
    # Save metrics
    save_metrics(metrics)
    
    # Save assignments
    save_assignments_csv(assignments)
    
    # Plot distributions
    predicted_phts = [a['predicted_pht'] for a in assignments]
    actual_phts = [p + random.uniform(-50, 50) for p in predicted_phts]  # Add some error
    latencies = [a['routing_latency_ms'] for a in assignments]
    
    plot_pht_error_distribution(predicted_phts, actual_phts)
    plot_latency_distribution(latencies)
    
    print("✅ Evaluation tests completed")

if __name__ == "__main__":
    test_evaluation()