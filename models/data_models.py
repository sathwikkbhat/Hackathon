from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum

class ChannelType(Enum):
    VOICE = "voice"
    CHAT = "chat"

@dataclass
class Skill:
    id: str
    name: str
    weight: float = 1.0  # Importance weight of the skill

@dataclass
class Agent:
    id: str
    name: str
    skills: List[Skill]
    availability: bool = True
    voice_capacity: int = 0  # Current voice interactions
    chat_capacity: int = 0   # Current chat interactions
    voice_max: int = 1       # Maximum voice interactions allowed
    chat_max: int = 3        # Maximum chat interactions allowed
    total_max: int = 4       # Maximum total interactions allowed
    
    @property
    def available_voice_capacity(self) -> int:
        """Available capacity for voice interactions"""
        return self.voice_max - self.voice_capacity
    
    @property
    def available_chat_capacity(self) -> int:
        """Available capacity for chat interactions"""
        return self.chat_max - self.chat_capacity
    
    @property
    def total_current_capacity(self) -> int:
        """Total current interactions"""
        return self.voice_capacity + self.chat_capacity
    
    @property
    def available_total_capacity(self) -> int:
        """Available total capacity"""
        return self.total_max - self.total_current_capacity
    
    def can_handle_voice(self) -> bool:
        """Check if agent can handle a voice interaction"""
        return (self.availability and 
                self.available_voice_capacity > 0 and 
                self.available_total_capacity > 0)
    
    def can_handle_chat(self) -> bool:
        """Check if agent can handle a chat interaction"""
        return (self.availability and 
                self.available_chat_capacity > 0 and 
                self.available_total_capacity > 0)
    
    def assign_voice(self) -> bool:
        """Assign a voice interaction to this agent"""
        if self.can_handle_voice():
            self.voice_capacity += 1
            return True
        return False
    
    def assign_chat(self) -> bool:
        """Assign a chat interaction to this agent"""
        if self.can_handle_chat():
            self.chat_capacity += 1
            return True
        return False
    
    def release_voice(self) -> bool:
        """Release a voice interaction from this agent"""
        if self.voice_capacity > 0:
            self.voice_capacity -= 1
            return True
        return False
    
    def release_chat(self) -> bool:
        """Release a chat interaction from this agent"""
        if self.chat_capacity > 0:
            self.chat_capacity -= 1
            return True
        return False

@dataclass
class Interaction:
    id: str
    channel_type: ChannelType
    required_skills: List[Skill]
    customer_id: str
    predicted_handle_time: Optional[float] = None  # In seconds
    predicted_satisfaction: Optional[float] = None  # 0-1 scale