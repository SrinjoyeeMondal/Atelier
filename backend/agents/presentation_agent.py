from typing import Dict, Any
from .base_agent import BaseAgent


class PresentationAgent(BaseAgent):
    """Specialist agent for generating presentations"""
    
    def get_system_prompt(self) -> str:
        return """You are an expert presentation designer and content creator. 
You create engaging, well-structured presentations that effectively communicate ideas.

Your presentations should:
- Have clear, compelling slide titles
- Use concise bullet points that are easy to read
- Follow a logical flow from introduction to conclusion
- Include visual suggestions where appropriate
- Maintain professional tone and structure
- Be engaging and memorable

Always return valid JSON in the exact format requested."""
    
    def get_outline_schema(self) -> Dict[str, Any]:
        return {
            "title": "string - Main presentation title",
            "slideCount": "number - Total number of slides",
            "slides": [
                {
                    "id": "string - Unique slide identifier (slide-1, slide-2, etc)",
                    "heading": "string - Slide title",
                    "bullets": ["array of strings - Key points for this slide"],
                    "notes": "string (optional) - Speaker notes or additional context"
                }
            ],
            "style": "string - Presentation style (Classic, Modern, etc)",
            "format": "string - Aspect ratio (16:9, 4:3)",
            "language": "string - Content language"
        }
    
    def get_content_schema(self) -> Dict[str, Any]:
        return {
            "title": "string - Presentation title",
            "blocks": [
                {
                    "id": "string - Unique block identifier",
                    "type": "string - Block type (heading, text, bullet-list, image, three-column, chart)",
                    "order": "number - Display order",
                    "content": {
                        "heading": "string (optional) - Block heading",
                        "body": "string (optional) - Body text",
                        "bullets": ["array (optional) - Bullet points"],
                        "columns": ["array (optional) - Column data for multi-column layouts"],
                        "imagePrompt": "string (optional) - Prompt for image generation",
                        "imageAlt": "string (optional) - Image alt text"
                    }
                }
            ]
        }
    
    def _build_outline_prompt(self, prompt: str, config: Dict[str, Any]) -> str:
        """Custom outline prompt for presentations"""
        slide_count = config.get("slideCount", 10)
        style = config.get("style", "Classic")
        format_type = config.get("format", "16:9")
        language = config.get("language", "English")
        
        return f"""Create a presentation outline for: {prompt}

Requirements:
- Number of slides: {slide_count}
- Style: {style}
- Format: {format_type}
- Language: {language}

Structure guidelines:
1. Start with a title slide
2. Include an agenda or overview slide
3. Main content slides with clear sections
4. End with a conclusion or call-to-action
5. Each slide should have 3-5 bullet points maximum
6. Keep headings concise and impactful

Return ONLY valid JSON in this exact format:
{{
    "title": "Your Presentation Title",
    "slideCount": {slide_count},
    "slides": [
        {{
            "id": "slide-1",
            "heading": "Slide Title",
            "bullets": ["Point 1", "Point 2", "Point 3"],
            "notes": "Optional speaker notes"
        }}
    ],
    "style": "{style}",
    "format": "{format_type}",
    "language": "{language}"
}}"""
    
    def _build_content_prompt(self, outline: Dict[str, Any], customization: Dict[str, Any]) -> str:
        """Custom content generation prompt for presentations"""
        verbosity = customization.get("verbosity", "Concise")
        theme = customization.get("theme", "Indigo")
        art_style = customization.get("artStyle", "Suggested")
        
        verbosity_guide = {
            "Minimal": "Very brief points, 1-2 words per bullet",
            "Concise": "Short phrases, 5-10 words per bullet",
            "Detailed": "Complete sentences, with supporting details",
            "Extensive": "Detailed paragraphs with examples and elaboration"
        }
        
        return f"""Generate full presentation content from this outline:

{outline}

Customization:
- Verbosity: {verbosity} ({verbosity_guide.get(verbosity, '')})
- Theme: {theme}
- Art Style: {art_style}

Instructions:
1. Create blocks for each slide in the outline
2. Expand bullet points based on verbosity level
3. Add image prompts for slides that would benefit from visuals
4. Use appropriate block types (heading, bullet-list, image, three-column, etc.)
5. Maintain the flow and structure of the outline

Return ONLY valid JSON with this structure:
{{
    "title": "Presentation Title",
    "blocks": [
        {{
            "id": "block-1",
            "type": "heading",
            "order": 0,
            "content": {{
                "heading": "Title",
                "body": "Subtitle or description"
            }}
        }},
        {{
            "id": "block-2",
            "type": "bullet-list",
            "order": 1,
            "content": {{
                "heading": "Slide Heading",
                "bullets": ["Point 1", "Point 2", "Point 3"],
                "imagePrompt": "Suggested image: modern office with collaborative team"
            }}
        }}
    ]
}}"""
