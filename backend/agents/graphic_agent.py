from typing import Dict, Any
from .base_agent import BaseAgent


class GraphicAgent(BaseAgent):
    """Specialist agent for generating graphics and visual designs"""
    
    def get_system_prompt(self) -> str:
        return """You are an expert graphic designer and visual communication specialist.
You create stunning, information-rich graphics that communicate complex ideas visually.

Your graphics should:
- Have clear visual hierarchy
- Use appropriate design principles (balance, contrast, alignment)
- Communicate information effectively
- Be visually appealing and on-brand
- Work well at various sizes
- Include all necessary elements and labels

Always return valid JSON in the exact format requested."""
    
    def get_outline_schema(self) -> Dict[str, Any]:
        return {
            "title": "string - Graphic title",
            "designType": "string - Type (Infographic, Poster, Team Structure, Invite, Calendar, Diagram, Logo, Social Post)",
            "elements": [
                {
                    "type": "string - Element type (heading, icon, text, shape, image, chart)",
                    "content": "string - Element content or description",
                    "position": "string - Placement hint (top, center, left, etc)"
                }
            ],
            "palette": "string - Color palette (Vibrant, Pastel, Monochrome, etc)",
            "aspectRatio": "string - Aspect ratio",
            "imageCount": "number - Number of images needed",
            "language": "string - Content language"
        }
    
    def get_content_schema(self) -> Dict[str, Any]:
        return {
            "title": "string - Graphic title",
            "designType": "string - Design type",
            "blocks": [
                {
                    "id": "string - Unique element identifier",
                    "type": "string - Element type",
                    "order": "number - Layer/display order",
                    "content": {
                        "text": "string (optional) - Text content",
                        "heading": "string (optional) - Heading text",
                        "icon": "string (optional) - Icon name/description",
                        "imagePrompt": "string (optional) - Image generation prompt",
                        "shape": "string (optional) - Shape type",
                        "color": "string (optional) - Color hint"
                    },
                    "style": {
                        "position": "string - Position (top, center, bottom, left, right)",
                        "size": "string - Size (small, medium, large)",
                        "alignment": "string - Alignment"
                    }
                }
            ],
            "palette": "string - Color palette",
            "aspectRatio": "string - Aspect ratio"
        }
    
    def _build_outline_prompt(self, prompt: str, config: Dict[str, Any]) -> str:
        """Custom outline prompt for graphics"""
        design_type = config.get("designType", "Infographic")
        palette = config.get("palette", "Vibrant")
        aspect_ratio = config.get("aspectRatio", "16:9")
        image_count = config.get("imageCount", 1)
        language = config.get("language", "English")
        
        type_guidelines = {
            "Infographic": "Visual data presentation with charts, icons, and statistics",
            "Poster": "Eye-catching promotional design with bold typography",
            "Team Structure": "Organizational chart or team hierarchy visualization",
            "Invite": "Event invitation with key details and visual appeal",
            "Calendar": "Calendar layout with dates and events",
            "Diagram": "Process flow or conceptual diagram",
            "Logo": "Brand identity mark with symbol and typography",
            "Social Post": "Social media graphic with engaging visuals"
        }
        
        return f"""Create a graphic design outline for: {prompt}

Requirements:
- Design Type: {design_type} - {type_guidelines.get(design_type, '')}
- Color Palette: {palette}
- Aspect Ratio: {aspect_ratio}
- Images Needed: {image_count}
- Language: {language}

Design Guidelines:
1. Plan visual hierarchy (most important elements first)
2. Include all necessary text, icons, and images
3. Specify placement and relationships between elements
4. Consider balance and white space
5. Ensure readability and clarity

Return ONLY valid JSON in this exact format:
{{
    "title": "Graphic Title",
    "designType": "{design_type}",
    "elements": [
        {{
            "type": "heading",
            "content": "Main Title",
            "position": "top"
        }},
        {{
            "type": "icon",
            "content": "rocket icon representing growth",
            "position": "center-left"
        }}
    ],
    "palette": "{palette}",
    "aspectRatio": "{aspect_ratio}",
    "imageCount": {image_count},
    "language": "{language}"
}}"""
    
    def _build_content_prompt(self, outline: Dict[str, Any], customization: Dict[str, Any]) -> str:
        """Custom content generation prompt for graphics"""
        theme = customization.get("theme", "Modern")
        art_style = customization.get("artStyle", "Illustration")
        
        return f"""Generate full graphic design specification from this outline:

{outline}

Customization:
- Theme: {theme}
- Art Style: {art_style}

Instructions:
1. Convert each element into a detailed block specification
2. Include exact text content, not just descriptions
3. Specify positions, sizes, and relationships
4. Add image generation prompts for visual elements
5. Ensure the design is cohesive and follows the palette

Return ONLY valid JSON with detailed blocks array."""
