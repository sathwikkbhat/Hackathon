from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import time
import uuid
from routing_engine import RoutingEngine
from models.data_models import Agent, Interaction, ChannelType, Skill

app = FastAPI(title="SQRS - Smart Queue Routing System API",
              description="API for real-time interaction routing",
              version="0.1.0")

# Global routing engine instance
routing_engine = RoutingEngine()

# Pydantic models for API
class SkillModel(BaseModel):
    id: str
    name: str
    weight: float = 1.0

class AgentModel(BaseModel):
    id: str
    name: str
    skills: List[SkillModel]
    availability: bool = True
    voice_max: int = 1
    chat_max: int = 3
    total_max: int = 4

class InteractionRequest(BaseModel):
    customer_id: str
    channel_type: ChannelType
    required_skills: List[SkillModel] = []

class InteractionResponse(BaseModel):
    interaction_id: str
    assigned_agent_id: Optional[str]
    predicted_handle_time: Optional[float]
    predicted_satisfaction: Optional[float]
    routing_time_ms: float

class AgentStatusResponse(BaseModel):
    agent_id: str
    name: str
    available: bool
    voice_capacity: int
    chat_capacity: int
    voice_max: int
    chat_max: int
    total_max: int
    total_current_capacity: int

# API Routes
@app.get("/")
async def root():
    return {"message": "SQRS - Smart Queue Routing System API"}

@app.post("/agents/", response_model=AgentModel)
async def add_agent(agent: AgentModel):
    """Add a new agent to the routing system"""
    # Convert Pydantic models to internal models
    skills = [Skill(s.id, s.name, s.weight) for s in agent.skills]
    
    new_agent = Agent(
        id=agent.id,
        name=agent.name,
        skills=skills,
        availability=agent.availability,
        voice_max=agent.voice_max,
        chat_max=agent.chat_max,
        total_max=agent.total_max
    )
    
    routing_engine.add_agent(new_agent)
    return agent

@app.delete("/agents/{agent_id}")
async def remove_agent(agent_id: str):
    """Remove an agent from the routing system"""
    success = routing_engine.remove_agent(agent_id)
    if not success:
        raise HTTPException(status_code=404, detail="Agent not found")
    return {"message": f"Agent {agent_id} removed successfully"}

@app.get("/agents/", response_model=List[AgentStatusResponse])
async def list_agents():
    """Get status of all agents"""
    agent_responses = []
    for agent in routing_engine.agents:
        agent_responses.append(AgentStatusResponse(
            agent_id=agent.id,
            name=agent.name,
            available=agent.availability,
            voice_capacity=agent.voice_capacity,
            chat_capacity=agent.chat_capacity,
            voice_max=agent.voice_max,
            chat_max=agent.chat_max,
            total_max=agent.total_max,
            total_current_capacity=agent.total_current_capacity
        ))
    return agent_responses

@app.post("/route/", response_model=InteractionResponse)
async def route_interaction(request: InteractionRequest):
    """Route an interaction to the best available agent"""
    start_time = time.time()
    
    # Convert Pydantic models to internal models
    skills = [Skill(s.id, s.name, s.weight) for s in request.required_skills]
    
    interaction = Interaction(
        id=str(uuid.uuid4()),
        channel_type=request.channel_type,
        required_skills=skills,
        customer_id=request.customer_id
    )
    
    # Route the interaction
    assigned_agent_id = routing_engine.route_interaction(interaction)
    
    end_time = time.time()
    routing_time_ms = (end_time - start_time) * 1000
    
    return InteractionResponse(
        interaction_id=interaction.id,
        assigned_agent_id=assigned_agent_id,
        predicted_handle_time=interaction.predicted_handle_time,
        predicted_satisfaction=interaction.predicted_satisfaction,
        routing_time_ms=routing_time_ms
    )

@app.post("/agents/{agent_id}/release/{channel_type}")
async def release_interaction(agent_id: str, channel_type: str):
    """Release an interaction from an agent"""
    agent = routing_engine.get_agent_by_id(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    success = False
    if channel_type.lower() == "voice":
        success = agent.release_voice()
    elif channel_type.lower() == "chat":
        success = agent.release_chat()
    else:
        raise HTTPException(status_code=400, detail="Invalid channel type. Use 'voice' or 'chat'")
    
    if not success:
        raise HTTPException(status_code=400, detail="Failed to release interaction")
    
    return {"message": f"Interaction released from agent {agent_id}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)