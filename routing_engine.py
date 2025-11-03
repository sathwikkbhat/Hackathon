import time
import random
from typing import List, Optional, Tuple
from models.data_models import Agent, Interaction, ChannelType, Skill
from models.ml_models import HandleTimeModel, SatisfactionModel
import os

class RoutingEngine:
    def __init__(self):
        self.agents: List[Agent] = []
        self.handle_time_model = HandleTimeModel()
        self.satisfaction_model = SatisfactionModel()
        self._load_models()
    
    def _load_models(self):
        """Load pre-trained models if they exist"""
        try:
            if os.path.exists('models/handle_time_model.pkl'):
                self.handle_time_model.load_model('models/handle_time_model.pkl')
                print("Loaded handle time model")
            
            if os.path.exists('models/satisfaction_model.pkl'):
                self.satisfaction_model.load_model('models/satisfaction_model.pkl')
                print("Loaded satisfaction model")
        except Exception as e:
            print(f"Could not load models: {e}")
            print("Using fallback calculation methods")
    
    def add_agent(self, agent: Agent):
        """Add an agent to the routing engine"""
        self.agents.append(agent)
    
    def remove_agent(self, agent_id: str) -> bool:
        """Remove an agent from the routing engine"""
        for i, agent in enumerate(self.agents):
            if agent.id == agent_id:
                del self.agents[i]
                return True
        return False
    
    def get_agent_by_id(self, agent_id: str) -> Optional[Agent]:
        """Get an agent by ID"""
        for agent in self.agents:
            if agent.id == agent_id:
                return agent
        return None
    
    def calculate_skill_match_score(self, agent: Agent, interaction: Interaction) -> float:
        """
        Calculate how well an agent's skills match the interaction requirements.
        Returns a score between 0 and 1, where 1 is a perfect match.
        """
        if not interaction.required_skills:
            return 1.0
        
        required_skill_ids = {skill.id for skill in interaction.required_skills}
        agent_skill_ids = {skill.id for skill in agent.skills}
        
        # Calculate intersection
        matching_skills = required_skill_ids.intersection(agent_skill_ids)
        
        if not required_skill_ids:
            return 1.0
            
        return len(matching_skills) / len(required_skill_ids)
    
    def calculate_predicted_handle_time(self, agent: Agent, interaction: Interaction) -> float:
        """
        Calculate predicted handle time for an agent handling an interaction.
        Uses ML model if available, otherwise falls back to heuristic.
        """
        # Prepare features for ML model
        skill_match_score = self.calculate_skill_match_score(agent, interaction)
        current_workload = agent.total_current_capacity / agent.total_max if agent.total_max > 0 else 0
        channel_type = 0 if interaction.channel_type == ChannelType.VOICE else 1
        interaction_complexity = min(1.0, len(interaction.required_skills) / 5.0)  # Normalize to 0-1
        
        features = {
            'skill_match_score': skill_match_score,
            'current_workload': current_workload,
            'channel_type': channel_type,
            'interaction_complexity': interaction_complexity
        }
        
        # Use ML model if available
        if self.handle_time_model.is_trained:
            try:
                return self.handle_time_model.predict(features)
            except Exception as e:
                print(f"ML model prediction failed: {e}")
        
        # Fallback to heuristic calculation
        # Base time depends on channel type
        base_time = 180.0 if interaction.channel_type == ChannelType.VOICE else 90.0
        
        # Adjust based on skill match (better skills = faster handling)
        skill_factor = 1.0 - (skill_match_score * 0.3)  # Up to 30% reduction for perfect skills
        
        # Adjust based on current workload (more busy = slower)
        workload_factor = 1.0 + (current_workload * 0.5)
        
        return base_time * skill_factor * workload_factor
    
    def calculate_predicted_satisfaction(self, agent: Agent, interaction: Interaction) -> float:
        """
        Calculate predicted customer satisfaction for an agent handling an interaction.
        Returns a score between 0 and 1.
        Uses ML model if available, otherwise falls back to heuristic.
        """
        # Prepare features for ML model
        skill_match_score = self.calculate_skill_match_score(agent, interaction)
        current_workload = agent.total_current_capacity / agent.total_max if agent.total_max > 0 else 0
        previous_satisfaction = 0.7  # Default assumption
        interaction_complexity = min(1.0, len(interaction.required_skills) / 5.0)  # Normalize to 0-1
        
        features = {
            'skill_match_score': skill_match_score,
            'current_workload': current_workload,
            'previous_satisfaction': previous_satisfaction,
            'interaction_complexity': interaction_complexity
        }
        
        # Use ML model if available
        if self.satisfaction_model.is_trained:
            try:
                return self.satisfaction_model.predict(features)
            except Exception as e:
                print(f"ML model prediction failed: {e}")
        
        # Fallback to heuristic calculation
        # Base satisfaction
        base_satisfaction = 0.7
        
        # Adjust based on skill match (better skills = higher satisfaction)
        skill_factor = skill_match_score * 0.3  # Up to 30% increase for perfect skills
        
        # Adjust based on current workload (less busy = higher satisfaction)
        workload_factor = (1.0 - current_workload) * 0.2
        
        satisfaction = base_satisfaction + skill_factor + workload_factor
        
        # Ensure it's between 0 and 1
        return max(0.0, min(1.0, satisfaction))
    
    def find_best_agent(self, interaction: Interaction) -> Optional[Tuple[Agent, float, float]]:
        """
        Find the best agent for an interaction based on:
        1. Skill matching
        2. Minimizing predicted handle time
        3. Maximizing predicted customer satisfaction
        
        Returns tuple of (Agent, predicted_handle_time, predicted_satisfaction) or None
        """
        start_time = time.time()
        
        best_agent = None
        best_score = float('-inf')
        best_pht = 0.0
        best_pcs = 0.0
        
        # Filter agents based on channel type and availability
        eligible_agents = []
        if interaction.channel_type == ChannelType.VOICE:
            eligible_agents = [a for a in self.agents if a.can_handle_voice()]
        else:  # CHAT
            eligible_agents = [a for a in self.agents if a.can_handle_chat()]
        
        for agent in eligible_agents:
            # Calculate metrics
            skill_match = self.calculate_skill_match_score(agent, interaction)
            
            # Skip agents with no skill match
            if skill_match == 0:
                continue
                
            pht = self.calculate_predicted_handle_time(agent, interaction)
            pcs = self.calculate_predicted_satisfaction(agent, interaction)
            
            # Create a composite score (higher is better)
            # We want high skill match, low handle time, high satisfaction
            score = (skill_match * 0.5) + ((1.0 - pht/300.0) * 0.3) + (pcs * 0.2)
            
            if score > best_score:
                best_score = score
                best_agent = agent
                best_pht = pht
                best_pcs = pcs
        
        end_time = time.time()
        routing_time = (end_time - start_time) * 1000  # Convert to milliseconds
        
        # Check if we meet the real-time requirement (<= 100ms)
        if routing_time > 100:
            print(f"WARNING: Routing took {routing_time:.2f}ms, exceeding 100ms target")
        
        if best_agent:
            return (best_agent, best_pht, best_pcs)
        return None
    
    def route_interaction(self, interaction: Interaction) -> Optional[str]:
        """
        Route an interaction to the best available agent.
        Returns the assigned agent ID or None if no suitable agent found.
        """
        result = self.find_best_agent(interaction)
        
        if result:
            agent, pht, pcs = result
            interaction.predicted_handle_time = pht
            interaction.predicted_satisfaction = pcs
            
            # Assign the interaction to the agent
            if interaction.channel_type == ChannelType.VOICE:
                success = agent.assign_voice()
            else:
                success = agent.assign_chat()
            
            if success:
                return agent.id
        
        return None