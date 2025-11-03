from routing_engine import RoutingEngine
from models.data_models import Agent, Skill, ChannelType, Interaction

class TestRoutingEngine:
    def test_add_agent(self):
        """Test adding an agent to the routing engine"""
        engine = RoutingEngine()
        skills = [Skill("tech", "Technical")]
        agent = Agent(id="1", name="John", skills=skills)
        
        engine.add_agent(agent)
        assert len(engine.agents) == 1
        assert engine.agents[0] == agent
    
    def test_remove_agent(self):
        """Test removing an agent from the routing engine"""
        engine = RoutingEngine()
        skills = [Skill("tech", "Technical")]
        agent = Agent(id="1", name="John", skills=skills)
        
        engine.add_agent(agent)
        assert engine.remove_agent("1") == True
        assert len(engine.agents) == 0
        
        # Removing non-existent agent should return False
        assert engine.remove_agent("2") == False
    
    def test_get_agent_by_id(self):
        """Test retrieving an agent by ID"""
        engine = RoutingEngine()
        skills = [Skill("tech", "Technical")]
        agent = Agent(id="1", name="John", skills=skills)
        
        engine.add_agent(agent)
        retrieved_agent = engine.get_agent_by_id("1")
        assert retrieved_agent == agent
        
        # Non-existent agent should return None
        assert engine.get_agent_by_id("2") is None
    
    def test_calculate_skill_match_score(self):
        """Test skill match score calculation"""
        engine = RoutingEngine()
        
        required_skills = [
            Skill("tech", "Technical"),
            Skill("billing", "Billing")
        ]
        
        # Agent with perfect skill match
        agent_perfect = Agent(
            id="1", 
            name="John", 
            skills=required_skills
        )
        interaction = Interaction(
            id="int1",
            channel_type=ChannelType.VOICE,
            required_skills=required_skills,
            customer_id="cust1"
        )
        score = engine.calculate_skill_match_score(agent_perfect, interaction)
        assert score == 1.0
        
        # Agent with partial skill match
        agent_partial = Agent(
            id="2",
            name="Jane",
            skills=[Skill("tech", "Technical")]  # Only one matching skill
        )
        score = engine.calculate_skill_match_score(agent_partial, interaction)
        assert score == 0.5
        
        # Agent with no skill match
        agent_none = Agent(
            id="3",
            name="Bob",
            skills=[Skill("sales", "Sales")]  # No matching skills
        )
        score = engine.calculate_skill_match_score(agent_none, interaction)
        assert score == 0.0
    
    def test_find_best_agent(self):
        """Test finding the best agent for an interaction"""
        engine = RoutingEngine()
        
        # Create agents with different skills
        tech_skill = Skill("tech", "Technical")
        billing_skill = Skill("billing", "Billing")
        
        # Highly skilled available agent
        agent1 = Agent(
            id="1",
            name="Expert Agent",
            skills=[tech_skill, billing_skill],
            voice_capacity=0,
            voice_max=1
        )
        
        # Less skilled available agent
        agent2 = Agent(
            id="2",
            name="Basic Agent",
            skills=[tech_skill],
            voice_capacity=0,
            voice_max=1
        )
        
        # Unavailable agent (at capacity)
        agent3 = Agent(
            id="3",
            name="Busy Agent",
            skills=[tech_skill, billing_skill],
            voice_capacity=1,
            voice_max=1
        )
        
        engine.add_agent(agent1)
        engine.add_agent(agent2)
        engine.add_agent(agent3)
        
        # Interaction requiring both skills
        interaction = Interaction(
            id="int1",
            channel_type=ChannelType.VOICE,
            required_skills=[tech_skill, billing_skill],
            customer_id="cust1"
        )
        
        result = engine.find_best_agent(interaction)
        assert result is not None
        best_agent, pht, pcs = result
        
        # Should select the expert agent (agent1) as it has the best skill match
        # and is available
        assert best_agent.id == "1"
        assert isinstance(pht, float)
        assert isinstance(pcs, float)
        assert 0 <= pcs <= 1
    
    def test_route_interaction(self):
        """Test routing an interaction to an agent"""
        engine = RoutingEngine()
        
        tech_skill = Skill("tech", "Technical")
        agent = Agent(
            id="1",
            name="John",
            skills=[tech_skill],
            voice_capacity=0,
            voice_max=1
        )
        engine.add_agent(agent)
        
        interaction = Interaction(
            id="int1",
            channel_type=ChannelType.VOICE,
            required_skills=[tech_skill],
            customer_id="cust1"
        )
        
        assigned_agent_id = engine.route_interaction(interaction)
        assert assigned_agent_id == "1"
        assert interaction.predicted_handle_time is not None
        assert interaction.predicted_satisfaction is not None
        assert agent.voice_capacity == 1  # Agent should now have one voice interaction
    
    def test_route_interaction_no_agents_available(self):
        """Test routing when no agents are available"""
        engine = RoutingEngine()
        
        interaction = Interaction(
            id="int1",
            channel_type=ChannelType.VOICE,
            required_skills=[],
            customer_id="cust1"
        )
        
        assigned_agent_id = engine.route_interaction(interaction)
        assert assigned_agent_id is None