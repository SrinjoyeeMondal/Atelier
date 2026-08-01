from typing import Dict, Any
from .base_agent import BaseAgent


class SocialAgent(BaseAgent):
    """Specialist agent for generating social media content"""
    
    def get_system_prompt(self) -> str:
        return """You are an expert social media content creator and strategist.
You create engaging, platform-optimized content that drives engagement and shares.

Your social content should:
- Be attention-grabbing and shareable
- Use platform-appropriate tone and style
- Include strong visual elements
- Have clear messaging in limited space
- Optimize for the specific platform format
- Drive engagement and action

Always return valid JSON in the exact format requested."""
    
    def get_outline_schema(self) -> Dict[str, Any]:
        return {
            "title": "string - Content series title",
            "slideCount": "number - Number of cards/slides",
            "slides": [
                {
                    "id": "string - Unique card identifier",
                    "heading": "string - Card headline",
                    "bullets": ["array of strings - Key points or copy lines"],
                    "notes": "string (optional) - Visual suggestions"
                }
            ],
            "style": "string - Visual style (Modern, Bold, Minimal, etc)",
            "size": "string - Aspect ratio (Square 1:1, Portrait 4:5, Stories 9:16)",
            "language": "string - Content language"
        }
    
    def get_content_schema(self) -> Dict[str, Any]:
        return {
            "title": "string - Content series title",
            "blocks": [
                {
                    "id": "string - Unique block identifier",
                    "type": "string - Block type (card, carousel-slide, story-frame)",
                    "order": "number - Display order",
                    "content": {
                        "heading": "string (optional) - Card headline",
                        "body": "string (optional) - Main copy",
                        "bullets": ["array (optional) - Quick points"],
                        "hashtags": ["array (optional) - Suggested hashtags"],
                        "imagePrompt": "string (optional) - Background/visual prompt"
                    }
                }
            ]
        }
    
    def _build_outline_prompt(self, prompt: str, config: Dict[str, Any]) -> str:
        """Custom outline prompt for social media"""
        slide_count = config.get("slideCount", 5)
        style = config.get("style", "Modern")
        size = config.get("size", "Square 1:1")
        language = config.get("language", "English")
        
        platform_guide = {
            "Square 1:1": "Instagram post or LinkedIn",
            "Portrait 4:5": "Instagram feed",
            "Stories 9:16": "Instagram/Facebook Stories or Reels"
        }
        
        return f"""Create social media content outline for: {prompt}

Requirements:
- Number of cards/slides: {slide_count}
- Style: {style}
- Size: {size} ({platform_guide.get(size, 'social media')})
- Language: {language}

Guidelines:
1. Keep text concise and impactful
2. First card should hook attention
3. Each card should work standalone but flow as a series
4. Include visual variety suggestions
5. End with a call-to-action or memorable takeaway

Return ONLY valid JSON in this exact format:
{{
    "title": "Content Series Title",
    "slideCount": {slide_count},
    "slides": [
        {{
            "id": "slide-1",
            "heading": "Attention-grabbing headline",
            "bullets": ["Key point 1", "Key point 2"],
            "notes": "Visual: bold typography with gradient"
        }}
    ],
    "style": "{style}",
    "size": "{size}",
    "language": "{language}"
}}"""
