from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import json
from openai import OpenAI
from anthropic import Anthropic
from loguru import logger

from config import settings


class BaseAgent(ABC):
    """Base class for all specialist content generation agents"""
    
    def __init__(self, provider: str = "openai", model: Optional[str] = None):
        self.provider = provider
        self.model = model or settings.DEFAULT_LLM_MODEL
        
        if provider == "openai":
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        elif provider == "anthropic":
            self.client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return the system prompt for this agent"""
        pass
    
    @abstractmethod
    def get_outline_schema(self) -> Dict[str, Any]:
        """Return the JSON schema for the outline this agent produces"""
        pass
    
    @abstractmethod
    def get_content_schema(self) -> Dict[str, Any]:
        """Return the JSON schema for the full content this agent produces"""
        pass
    
    def generate_outline(self, prompt: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Generate an outline from a prompt"""
        try:
            user_prompt = self._build_outline_prompt(prompt, config)
            system_prompt = self.get_system_prompt()
            
            response = self._call_llm(system_prompt, user_prompt)
            outline = self._parse_json_response(response)
            
            return outline
        except Exception as e:
            logger.error(f"Error generating outline: {str(e)}")
            raise
    
    def generate_content(self, outline: Dict[str, Any], customization: Dict[str, Any]) -> Dict[str, Any]:
        """Generate full content from an outline"""
        try:
            user_prompt = self._build_content_prompt(outline, customization)
            system_prompt = self.get_system_prompt()
            
            response = self._call_llm(system_prompt, user_prompt)
            content = self._parse_json_response(response)
            
            return content
        except Exception as e:
            logger.error(f"Error generating content: {str(e)}")
            raise
    
    def _build_outline_prompt(self, prompt: str, config: Dict[str, Any]) -> str:
        """Build the prompt for outline generation"""
        config_str = "\n".join([f"- {k}: {v}" for k, v in config.items()])
        
        return f"""Generate an outline for the following topic:

Topic: {prompt}

Configuration:
{config_str}

Return ONLY valid JSON matching this schema:
{json.dumps(self.get_outline_schema(), indent=2)}

Make sure the outline is well-structured, engaging, and follows the configuration parameters."""
    
    def _build_content_prompt(self, outline: Dict[str, Any], customization: Dict[str, Any]) -> str:
        """Build the prompt for full content generation"""
        verbosity = customization.get("verbosity", "Concise")
        theme = customization.get("theme", "Default")
        
        return f"""Generate full content based on this outline:

{json.dumps(outline, indent=2)}

Customization:
- Verbosity: {verbosity}
- Theme: {theme}

Verbosity guidelines:
- Minimal: Very brief, bullet points only
- Concise: Short paragraphs, key points
- Detailed: Full paragraphs with examples
- Extensive: Comprehensive coverage with deep explanations

Return ONLY valid JSON matching this schema:
{json.dumps(self.get_content_schema(), indent=2)}"""
    
    def _call_llm(self, system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
        """Call the LLM API"""
        if self.provider == "openai":
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature,
                response_format={"type": "json_object"}
            )
            return response.choices[0].message.content
        
        elif self.provider == "anthropic":
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature
            )
            return response.content[0].text
        
        raise ValueError(f"Unsupported provider: {self.provider}")
    
    def _parse_json_response(self, response: str, max_retries: int = 3) -> Dict[str, Any]:
        """Parse JSON from LLM response with retry logic"""
        for attempt in range(max_retries):
            try:
                # Try to extract JSON if wrapped in markdown
                if "```json" in response:
                    start = response.find("```json") + 7
                    end = response.find("```", start)
                    response = response[start:end].strip()
                elif "```" in response:
                    start = response.find("```") + 3
                    end = response.find("```", start)
                    response = response[start:end].strip()
                
                return json.loads(response)
            
            except json.JSONDecodeError as e:
                logger.warning(f"JSON parse error (attempt {attempt + 1}): {str(e)}")
                if attempt == max_retries - 1:
                    raise
        
        raise ValueError("Failed to parse JSON response after retries")
    
    def generate_from_text(self, text: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Generate outline from pasted text (skips research step)"""
        try:
            system_prompt = self.get_system_prompt()
            user_prompt = f"""Convert the following text into a structured outline:

{text}

Configuration:
{json.dumps(config, indent=2)}

Return ONLY valid JSON matching this schema:
{json.dumps(self.get_outline_schema(), indent=2)}"""
            
            response = self._call_llm(system_prompt, user_prompt)
            outline = self._parse_json_response(response)
            
            return outline
        except Exception as e:
            logger.error(f"Error generating from text: {str(e)}")
            raise
