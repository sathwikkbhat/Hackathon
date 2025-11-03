from models.data_models import Agent, Skill, ChannelType, Interaction

class TestAgent:
    def test_agent_initialization(self):
        """Test that agent is initialized with correct default values"""
        skills = [Skill("tech", "Technical")]
        agent = Agent(id="1", name="John", skills=skills)
        
        assert agent.id == "1"
        assert agent.name == "John"
        assert agent.skills == skills
        assert agent.availability == True
        assert agent.voice_capacity == 0
        assert agent.chat_capacity == 0
        assert agent.voice_max == 1
        assert agent.chat_max == 3
        assert agent.total_max == 4
    
    def test_agent_capacity_properties(self):
        """Test agent capacity property calculations"""
        skills = [Skill("tech", "Technical")]
        agent = Agent(
            id="1", 
            name="John", 
            skills=skills,
            voice_capacity=0,
            chat_capacity=2,
            voice_max=1,
            chat_max=3,
            total_max=4
        )
        
        assert agent.available_voice_capacity == 1
        assert agent.available_chat_capacity == 1
        assert agent.total_current_capacity == 2
        assert agent.available_total_capacity == 2
    
    def test_agent_can_handle_voice(self):
        """Test agent voice handling capability"""
        skills = [Skill("tech", "Technical")]
        agent = Agent(id="1", name="John", skills=skills)
        
        # Should be able to handle voice when available
        assert agent.can_handle_voice() == True
        
        # Should not be able to handle when at capacity
        agent.voice_capacity = 1
        assert agent.can_handle_voice() == False
    
    def test_agent_can_handle_chat(self):
        """Test agent chat handling capability"""
        skills = [Skill("tech", "Technical")]
        agent = Agent(id="1", name="John", skills=skills)
        
        # Should be able to handle chat when available
        assert agent.can_handle_chat() == True
        
        # Should not be able to handle when at capacity
        agent.chat_capacity = 3
        assert agent.can_handle_chat() == False
    
    def test_agent_assign_voice(self):
        """Test assigning voice interaction to agent"""
        skills = [Skill("tech", "Technical")]
        agent = Agent(id="1", name="John", skills=skills)
        
        # Should successfully assign when capacity available
        assert agent.assign_voice() == True
        assert agent.voice_capacity == 1
        
        # Should fail when at capacity
        agent.voice_capacity = 1
        assert agent.assign_voice() == False
    
    def test_agent_assign_chat(self):
        """Test assigning chat interaction to agent"""
        skills = [Skill("tech", "Technical")]
        agent = Agent(id="1", name="John", skills=skills)
        
        # Should successfully assign when capacity available
        assert agent.assign_chat() == True
        assert agent.chat_capacity == 1
        
        # Should fail when at capacity
        agent.chat_capacity = 3
        assert agent.assign_chat() == False
    
    def test_agent_release_voice(self):
        """Test releasing voice interaction from agent"""
        skills = [Skill("tech", "Technical")]
        agent = Agent(id="1", name="John", skills=skills, voice_capacity=1)
        
        # Should successfully release when interactions exist
        assert agent.release_voice() == True
        assert agent.voice_capacity == 0
        
        # Should fail when no interactions exist
        assert agent.release_voice() == False
    
    def test_agent_release_chat(self):
        """Test releasing chat interaction from agent"""
        skills = [Skill("tech", "Technical")]
        agent = Agent(id="1", name="John", skills=skills, chat_capacity=2)
        
        # Should successfully release when interactions exist
        assert agent.release_chat() == True
        assert agent.chat_capacity == 1
        
        # Should fail when no interactions exist
        agent.chat_capacity = 0
        assert agent.release_chat() == False

class TestInteraction:
    def test_interaction_initialization(self):
        """Test that interaction is initialized correctly"""
        skills = [Skill("tech", "Technical")]
        interaction = Interaction(
            id="int1",
            channel_type=ChannelType.VOICE,
            required_skills=skills,
            customer_id="cust1"
        )
        
        assert interaction.id == "int1"
        assert interaction.channel_type == ChannelType.VOICE
        assert interaction.required_skills == skills
        assert interaction.customer_id == "cust1"
        assert interaction.predicted_handle_time is None
        assert interaction.predicted_satisfaction is None