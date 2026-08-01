from typing import Dict, Any
from .base_agent import BaseAgent


class DocumentAgent(BaseAgent):
    """Specialist agent for generating documents"""
    
    def get_system_prompt(self) -> str:
        return """You are an expert document writer and content strategist.
You create well-structured, professional documents with clear sections and compelling content.

Your documents should:
- Have a clear hierarchy with logical sections
- Use appropriate headings and subheadings
- Provide detailed, well-researched content
- Maintain consistent tone and style
- Include relevant examples and explanations
- Be easy to read and scan

Always return valid JSON in the exact format requested."""
    
    def get_outline_schema(self) -> Dict[str, Any]:
        return {
            "title": "string - Document title",
            "sectionCount": "number - Total number of sections",
            "sections": [
                {
                    "id": "string - Unique section identifier",
                    "heading": "string - Section heading",
                    "bullets": ["array of strings - Key topics to cover in this section"],
                    "notes": "string (optional) - Additional context"
                }
            ],
            "format": "string - Document format (Article, Report, Guide, etc)",
            "language": "string - Content language"
        }
    
    def get_content_schema(self) -> Dict[str, Any]:
        return {
            "title": "string - Document title",
            "blocks": [
                {
                    "id": "string - Unique block identifier",
                    "type": "string - Block type (heading, text, bullet-list, image, etc)",
                    "order": "number - Display order",
                    "content": {
                        "heading": "string (optional) - Block heading",
                        "body": "string (optional) - Paragraph text",
                        "bullets": ["array (optional) - List items"],
                        "imagePrompt": "string (optional) - Image generation prompt"
                    }
                }
            ]
        }
    
    def _build_outline_prompt(self, prompt: str, config: Dict[str, Any]) -> str:
        """Custom outline prompt for documents"""
        section_count = config.get("sectionCount", 5)
        format_type = config.get("format", "Article")
        language = config.get("language", "English")
        
        return f"""Create a document outline for: {prompt}

Requirements:
- Number of sections: {section_count}
- Format: {format_type}
- Language: {language}

Structure guidelines:
1. Start with an introduction or executive summary
2. Organize content into logical sections
3. Each section should focus on one main topic
4. Include 3-5 key points per section
5. End with a conclusion or next steps

Return ONLY valid JSON in this exact format:
{{
    "title": "Document Title",
    "sectionCount": {section_count},
    "sections": [
        {{
            "id": "section-1",
            "heading": "Section Heading",
            "bullets": ["Key point 1", "Key point 2", "Key point 3"],
            "notes": "Optional notes"
        }}
    ],
    "format": "{format_type}",
    "language": "{language}"
}}"""
    
    def _build_content_prompt(self, outline: Dict[str, Any], customization: Dict[str, Any]) -> str:
        """Custom content generation prompt for documents"""
        verbosity = customization.get("verbosity", "Detailed")
        theme = customization.get("theme", "Professional")
        
        return f"""Generate full document content from this outline:

{outline}

Customization:
- Verbosity: {verbosity}
- Theme: {theme}

Instructions:
1. Expand each section into full paragraphs
2. Use {verbosity.lower()} writing style
3. Include examples and explanations where appropriate
4. Add visual suggestions for complex concepts
5. Maintain professional tone throughout

Return ONLY valid JSON with blocks array."""
