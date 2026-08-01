"""
Template renderer service for converting JSON blocks to template components.

This handles the mapping from content blocks to visual layouts.
"""

from typing import Dict, Any, List
from loguru import logger


class TemplateRenderer:
    """Renders blocks into template-ready format"""
    
    def __init__(self):
        self.block_type_mapping = {
            "heading": self._render_heading,
            "text": self._render_text,
            "bullet-list": self._render_bullet_list,
            "image": self._render_image,
            "three-column": self._render_three_column,
            "chart": self._render_chart,
            "code": self._render_code,
            "hero": self._render_hero,
            "card": self._render_card,
        }
    
    def render_blocks(self, blocks: List[Dict[str, Any]], theme: str = "Default") -> List[Dict[str, Any]]:
        """
        Render all blocks for a project.
        Applies theme and converts to template format.
        """
        rendered = []
        
        for block in blocks:
            try:
                rendered_block = self.render_block(block, theme)
                rendered.append(rendered_block)
            except Exception as e:
                logger.error(f"Error rendering block {block.get('id')}: {str(e)}")
                # Continue with other blocks
        
        return rendered
    
    def render_block(self, block: Dict[str, Any], theme: str = "Default") -> Dict[str, Any]:
        """
        Render a single block with theme applied.
        Dispatches to specific renderer based on block type.
        """
        block_type = block.get("type", "text")
        renderer = self.block_type_mapping.get(block_type, self._render_text)
        
        rendered = renderer(block, theme)
        
        # Apply theme colors and styles
        rendered = self._apply_theme(rendered, theme)
        
        return rendered
    
    def _render_heading(self, block: Dict[str, Any], theme: str) -> Dict[str, Any]:
        """Render heading block"""
        content = block.get("content", {})
        style = block.get("style", {})
        
        return {
            "id": block.get("id"),
            "type": "heading",
            "order": block.get("order", 0),
            "html": f"<h1>{content.get('heading', '')}</h1>",
            "content": content,
            "style": style
        }
    
    def _render_text(self, block: Dict[str, Any], theme: str) -> Dict[str, Any]:
        """Render text block"""
        content = block.get("content", {})
        style = block.get("style", {})
        
        heading = content.get("heading", "")
        body = content.get("body", "")
        
        html = ""
        if heading:
            html += f"<h2>{heading}</h2>"
        if body:
            html += f"<p>{body}</p>"
        
        return {
            "id": block.get("id"),
            "type": "text",
            "order": block.get("order", 0),
            "html": html,
            "content": content,
            "style": style
        }
    
    def _render_bullet_list(self, block: Dict[str, Any], theme: str) -> Dict[str, Any]:
        """Render bullet list block"""
        content = block.get("content", {})
        style = block.get("style", {})
        
        heading = content.get("heading", "")
        bullets = content.get("bullets", [])
        
        html = ""
        if heading:
            html += f"<h2>{heading}</h2>"
        
        if bullets:
            html += "<ul>"
            for bullet in bullets:
                html += f"<li>{bullet}</li>"
            html += "</ul>"
        
        return {
            "id": block.get("id"),
            "type": "bullet-list",
            "order": block.get("order", 0),
            "html": html,
            "content": content,
            "style": style
        }
    
    def _render_image(self, block: Dict[str, Any], theme: str) -> Dict[str, Any]:
        """Render image block"""
        content = block.get("content", {})
        style = block.get("style", {})
        
        image_url = content.get("imageUrl", "")
        image_alt = content.get("imageAlt", "")
        heading = content.get("heading", "")
        
        html = ""
        if heading:
            html += f"<h2>{heading}</h2>"
        if image_url:
            html += f'<img src="{image_url}" alt="{image_alt}" />'
        
        return {
            "id": block.get("id"),
            "type": "image",
            "order": block.get("order", 0),
            "html": html,
            "content": content,
            "style": style
        }
    
    def _render_three_column(self, block: Dict[str, Any], theme: str) -> Dict[str, Any]:
        """Render three-column layout block"""
        content = block.get("content", {})
        style = block.get("style", {})
        
        heading = content.get("heading", "")
        columns = content.get("columns", [])
        
        html = ""
        if heading:
            html += f"<h2>{heading}</h2>"
        
        html += '<div class="columns">'
        for col in columns:
            html += '<div class="column">'
            html += f"<h3>{col.get('title', '')}</h3>"
            html += f"<p>{col.get('body', '')}</p>"
            html += '</div>'
        html += '</div>'
        
        return {
            "id": block.get("id"),
            "type": "three-column",
            "order": block.get("order", 0),
            "html": html,
            "content": content,
            "style": style
        }
    
    def _render_chart(self, block: Dict[str, Any], theme: str) -> Dict[str, Any]:
        """Render chart block"""
        content = block.get("content", {})
        style = block.get("style", {})
        
        return {
            "id": block.get("id"),
            "type": "chart",
            "order": block.get("order", 0),
            "content": content,
            "style": style,
            "chartData": content.get("chartData", {})
        }
    
    def _render_code(self, block: Dict[str, Any], theme: str) -> Dict[str, Any]:
        """Render code block"""
        content = block.get("content", {})
        style = block.get("style", {})
        
        code = content.get("code", "")
        language = content.get("language", "")
        
        html = f'<pre><code class="language-{language}">{code}</code></pre>'
        
        return {
            "id": block.get("id"),
            "type": "code",
            "order": block.get("order", 0),
            "html": html,
            "content": content,
            "style": style
        }
    
    def _render_hero(self, block: Dict[str, Any], theme: str) -> Dict[str, Any]:
        """Render hero section for webpages"""
        content = block.get("content", {})
        style = block.get("style", {})
        
        heading = content.get("heading", "")
        body = content.get("body", "")
        cta_text = content.get("ctaText", "")
        
        html = '<div class="hero">'
        html += f"<h1>{heading}</h1>"
        html += f"<p>{body}</p>"
        if cta_text:
            html += f'<button>{cta_text}</button>'
        html += '</div>'
        
        return {
            "id": block.get("id"),
            "type": "hero",
            "order": block.get("order", 0),
            "html": html,
            "content": content,
            "style": style
        }
    
    def _render_card(self, block: Dict[str, Any], theme: str) -> Dict[str, Any]:
        """Render card for social media"""
        content = block.get("content", {})
        style = block.get("style", {})
        
        return {
            "id": block.get("id"),
            "type": "card",
            "order": block.get("order", 0),
            "content": content,
            "style": style
        }
    
    def _apply_theme(self, rendered_block: Dict[str, Any], theme: str) -> Dict[str, Any]:
        """Apply theme colors and styles to rendered block"""
        theme_colors = {
            "Indigo": {"primary": "#4F46E5", "secondary": "#818CF8", "background": "#F5F3FF"},
            "Atacama": {"primary": "#DC2626", "secondary": "#FCA5A5", "background": "#FEF2F2"},
            "Blueberry": {"primary": "#2563EB", "secondary": "#93C5FD", "background": "#EFF6FF"},
            "Cornfield": {"primary": "#F59E0B", "secondary": "#FCD34D", "background": "#FFFBEB"},
            "Ash": {"primary": "#374151", "secondary": "#9CA3AF", "background": "#F9FAFB"},
            "Clementa": {"primary": "#10B981", "secondary": "#6EE7B7", "background": "#ECFDF5"},
        }
        
        colors = theme_colors.get(theme, theme_colors["Indigo"])
        
        if "style" not in rendered_block:
            rendered_block["style"] = {}
        
        rendered_block["style"]["themeColors"] = colors
        
        return rendered_block


# Global renderer instance
template_renderer = TemplateRenderer()


def get_renderer() -> TemplateRenderer:
    """Get the global template renderer instance"""
    return template_renderer
