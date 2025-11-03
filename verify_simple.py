#!/usr/bin/env python3
"""
Simple verification script for the SQRS system.
"""

import sys
import os

def test_imports():
    """Test that all modules can be imported."""
    modules = [
        "src.config",
        "src.sim_data",
        "src.data_layer",
        "src.filter_engine",
        "src.models.features",
        "src.models.infer",
        "src.scoring_utils",
        "src.routing_score",
        "src.routing_engine",
        "src.api.webhook_sim"
    ]
    
    print("Testing module imports...")
    success = True
    for module in modules:
        try:
            __import__(module)
            print(f"  ✅ {module}")
        except ImportError as e:
            print(f"  ❌ {module} - {e}")
            success = False
    
    return success

def test_core_functionality():
    """Test core functionality."""
    try:
        from src.sim_data import generate_agents, generate_interactions
        agents = generate_agents(5)
        interactions = generate_interactions(3)
        print(f"  ✅ Data generation - {len(agents)} agents, {len(interactions)} interactions")
        
        from src.data_layer import AgentStore, InteractionQueue
        store = AgentStore()
        for agent in agents:
            store.add_agent(agent)
        print(f"  ✅ Agent store - {len(store._agents)} agents loaded")
        
        from src.filter_engine import filter_candidates
        print("  ✅ Filter engine imported")
        
        from src.scoring_utils import skill_match_score
        score = skill_match_score(agents[0]['SkillProfile'], interactions[0]['RequiredSkills'])
        print(f"  ✅ Scoring utilities - skill match score: {score:.3f}")
        
        from src.routing_score import calculate_routing_score
        rs = calculate_routing_score(agents[0], interactions[0])
        print(f"  ✅ Routing score - RS: {rs:.4f}")
        
        return True
    except Exception as e:
        print(f"  ❌ Core functionality test failed: {e}")
        return False

def main():
    print("=== SQRS Simple Verification ===\n")
    
    imports_ok = test_imports()
    print()
    core_ok = test_core_functionality()
    
    print("\n=== Verification Summary ===")
    if imports_ok and core_ok:
        print("🎉 All verifications passed! SQRS is ready for use.")
        print("\nQuick start:")
        print("  python -m src.sim_data --agents 200 --interactions 200")
        print("  python -m src.models.train_pht_pcs")
        print("  python -m src.routing_engine --simulate 50")
        return 0
    else:
        print("❌ Some verifications failed.")
        return 1

if __name__ == "__main__":
    sys.exit(main())