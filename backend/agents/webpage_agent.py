from typing import Dict, Any
from .base_agent import BaseAgent


class WebpageAgent(BaseAgent):
    """Specialist agent for generating webpages"""
    
    def get_system_prompt(self) -> str:
        return """You are an expert web content strategist and UX writer.
You create engaging, conversion-focused webpage content that's optimized for the web.

Your webpages should:
- Have compelling headlines and clear value propositions
- Use scannable content with short paragraphs
- Include strong calls-to-action
- Be optimized for both desktop and mobile
- Follow web best practices for readability
- Focus on user benefits and outcomes

Always return valid JSON in the exact format requested."""
    
    def get_outline_schema(self) -> Dict[str, Any]:
        return {
            "title": "string - Page title",
            "sectionCount": "number - Total number of sections",
            "sections": [
                {
                    "id": "string - Unique section identifier",
                    "heading": "string - Section heading",
                    "bullets": ["array of strings - Key content points"],
                    "notes": "string (optional) - Section purpose/CTA"
                }
            ],
            "language": "string - Content language"
        }
    
    def get_content_schema(self) -> Dict[str, Any]:
        return {
            "title": "string - Webpage title",
            "blocks": [
                {
                    "id": "string - Unique block identifier",
                    "type": "string - Block type (hero, text, bullet-list, image, etc)",
                    "order": "number - Display order",
                    "content": {
                        "heading": "string (optional) - Section heading",
                        "body": "string (optional) - Body text",
                        "bullets": ["array (optional) - Feature list"],
                        "ctaText": "string (optional) - Call-to-action button text",
                        "imagePrompt": "string (optional) - Hero/feature image prompt"
                    }
                }
            ]
        }
    
    def _build_outline_prompt(self, prompt: str, config: Dict[str, Any]) -> str:
        """Custom outline prompt for webpages"""
        section_count = config.get("sectionCount", 5)
        language = config.get("language", "English")
        
        return f"""Create a webpage outline for: {prompt}

Requirements:
- Number of sections: {section_count}
- Language: {language}

Structure guidelines:
1. Start with a hero section (main headline + value proposition)
2. Include feature/benefit sections
3. Add social proof or testimonials if relevant
4. Include a clear call-to-action
5. Keep content web-friendly and scannable

Return ONLY valid JSON in this exact format:
{{
    "title": "Page Title",
    "sectionCount": {section_count},
    "sections": [
        {{
            "id": "section-1",
            "heading": "Section Heading",
            "bullets": ["Key point 1", "Key point 2"],
            "notes": "CTA: Sign up now"
        }}
    ],
    "language": "{language}"
}}"""
