from typing import Dict, Any, Literal
from .base_agent import BaseAgent
from .presentation_agent import PresentationAgent
from .document_agent import DocumentAgent
from .webpage_agent import WebpageAgent
from .social_agent import SocialAgent
from .graphic_agent import GraphicAgent


ContentType = Literal["presentation", "document", "webpage", "social", "graphic"]


class AgentRouter:
    """Routes content generation requests to the appropriate specialist agent"""
    
    def __init__(self):
        self._agents: Dict[str, BaseAgent] = {
            "presentation": PresentationAgent(),
            "document": DocumentAgent(),
            "webpage": WebpageAgent(),
            "social": SocialAgent(),
            "graphic": GraphicAgent()
        }
    
    def get_agent(self, content_type: ContentType) -> BaseAgent:
        """Get the specialist agent for the given content type"""
        agent = self._agents.get(content_type)
        if not agent:
            raise ValueError(f"Unsupported content type: {content_type}")
        return agent
    
    def generate_outline(
        self, 
        content_type: ContentType, 
        prompt: str, 
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate an outline using the appropriate agent"""
        agent = self.get_agent(content_type)
        return agent.generate_outline(prompt, config)
    
    def generate_content(
        self,
        content_type: ContentType,
        outline: Dict[str, Any],
        customization: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate full content using the appropriate agent"""
        agent = self.get_agent(content_type)
        return agent.generate_content(outline, customization)
    
    def generate_from_text(
        self,
        content_type: ContentType,
        text: str,
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate outline from pasted text using the appropriate agent"""
        agent = self.get_agent(content_type)
        return agent.generate_from_text(text, config)
    
    def get_supported_types(self) -> list[str]:
        """Get list of supported content types"""
        return list(self._agents.keys())


# Global router instance
agent_router = AgentRouter()
