"""
Export service for rendering content to PDF/PPTX formats.
"""

from typing import List, Dict, Any
import os
from datetime import datetime
from loguru import logger

from fpdf import FPDF

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

from config import settings
from services.template_renderer import get_renderer


class PDF(FPDF):
    """Custom PDF class with header/footer"""
    
    def __init__(self, title: str):
        super().__init__()
        self.doc_title = title
    
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, self.doc_title, 0, 1, 'C')
        self.ln(5)
    
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')


async def export_to_pdf(
    project_id: str,
    title: str,
    blocks: List[Dict[str, Any]],
    theme: str = "Default"
) -> str:
    """
    Export project to PDF format using fpdf2.
    
    Returns:
        Path to generated PDF file
    """
    try:
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{project_id}_{timestamp}.pdf"
        filepath = os.path.join(settings.EXPORT_DIR, filename)
        
        # Create PDF
        pdf = PDF(title)
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        
        # Render blocks
        renderer = get_renderer()
        rendered_blocks = renderer.render_blocks(blocks, theme)
        
        # Add content blocks
        for block in rendered_blocks:
            block_type = block.get("type", "text")
            content = block.get("content", {})
            
            if block_type == "heading":
                heading = content.get("heading", "")
                pdf.set_font('Arial', 'B', 20)
                pdf.multi_cell(0, 10, heading)
                pdf.ln(5)
            
            elif block_type == "text":
                heading = content.get("heading", "")
                body = content.get("body", "")
                
                if heading:
                    pdf.set_font('Arial', 'B', 14)
                    pdf.multi_cell(0, 8, heading)
                    pdf.ln(2)
                
                if body:
                    pdf.set_font('Arial', '', 11)
                    pdf.multi_cell(0, 6, body)
                    pdf.ln(5)
            
            elif block_type == "bullet-list":
                heading = content.get("heading", "")
                bullets = content.get("bullets", [])
                
                if heading:
                    pdf.set_font('Arial', 'B', 14)
                    pdf.multi_cell(0, 8, heading)
                    pdf.ln(2)
                
                pdf.set_font('Arial', '', 11)
                for bullet in bullets:
                    pdf.cell(10, 6, '')
                    pdf.multi_cell(0, 6, f"• {bullet}")
                
                pdf.ln(5)
            
            elif block_type == "image":
                heading = content.get("heading", "")
                image_url = content.get("imageUrl", "")
                
                if heading:
                    pdf.set_font('Arial', 'B', 14)
                    pdf.multi_cell(0, 8, heading)
                    pdf.ln(2)
                
                # TODO: Add image support
                pdf.set_font('Arial', 'I', 10)
                pdf.cell(0, 6, f"[Image: {image_url}]")
                pdf.ln(5)
        
        # Save PDF
        pdf.output(filepath)
        
        logger.info(f"PDF exported successfully: {filepath}")
        return filepath
        
    except Exception as e:
        logger.error(f"Error exporting to PDF: {str(e)}")
        raise


async def export_to_pptx(
    project_id: str,
    title: str,
    blocks: List[Dict[str, Any]],
    theme: str = "Default"
) -> str:
    """
    Export project to PowerPoint (PPTX) format.
    
    Returns:
        Path to generated PPTX file
    """
    try:
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{project_id}_{timestamp}.pptx"
        filepath = os.path.join(settings.EXPORT_DIR, filename)
        
        # Create presentation
        prs = Presentation()
        prs.slide_width = Inches(10)  # 16:9 aspect ratio
        prs.slide_height = Inches(5.625)
        
        # Title slide
        title_slide_layout = prs.slide_layouts[0]
        slide = prs.slides.add_slide(title_slide_layout)
        slide.shapes.title.text = title
        
        # Render blocks
        renderer = get_renderer()
        rendered_blocks = renderer.render_blocks(blocks, theme)
        
        # Add content slides
        for block in rendered_blocks:
            block_type = block.get("type", "text")
            content = block.get("content", {})
            
            if block_type == "heading":
                # Title slide
                layout = prs.slide_layouts[0]
                slide = prs.slides.add_slide(layout)
                slide.shapes.title.text = content.get("heading", "")
            
            elif block_type in ["text", "bullet-list"]:
                # Content slide with title and body
                layout = prs.slide_layouts[1]  # Title and Content
                slide = prs.slides.add_slide(layout)
                
                heading = content.get("heading", "")
                if heading:
                    slide.shapes.title.text = heading
                
                # Add body or bullets
                if block_type == "bullet-list":
                    bullets = content.get("bullets", [])
                    text_frame = slide.shapes.placeholders[1].text_frame
                    
                    for i, bullet in enumerate(bullets):
                        if i == 0:
                            p = text_frame.paragraphs[0]
                        else:
                            p = text_frame.add_paragraph()
                        
                        p.text = bullet
                        p.level = 0
                        p.font.size = Pt(18)
                
                else:
                    body = content.get("body", "")
                    if body:
                        text_frame = slide.shapes.placeholders[1].text_frame
                        text_frame.text = body
                        text_frame.paragraphs[0].font.size = Pt(18)
            
            elif block_type == "three-column":
                # Blank slide for custom layout
                layout = prs.slide_layouts[6]  # Blank
                slide = prs.slides.add_slide(layout)
                
                heading = content.get("heading", "")
                if heading:
                    # Add title
                    txBox = slide.shapes.add_textbox(
                        Inches(0.5), Inches(0.5),
                        Inches(9), Inches(0.8)
                    )
                    tf = txBox.text_frame
                    p = tf.paragraphs[0]
                    p.text = heading
                    p.font.size = Pt(28)
                    p.font.bold = True
                
                # Add columns
                columns = content.get("columns", [])
                col_width = Inches(2.8)
                start_x = Inches(0.5)
                start_y = Inches(1.8)
                
                for i, col in enumerate(columns[:3]):
                    x = start_x + (i * Inches(3.2))
                    
                    txBox = slide.shapes.add_textbox(
                        x, start_y,
                        col_width, Inches(3)
                    )
                    tf = txBox.text_frame
                    
                    # Column title
                    p = tf.paragraphs[0]
                    p.text = col.get("title", "")
                    p.font.size = Pt(20)
                    p.font.bold = True
                    
                    # Column body
                    p = tf.add_paragraph()
                    p.text = col.get("body", "")
                    p.font.size = Pt(14)
        
        # Save presentation
        prs.save(filepath)
        
        logger.info(f"PPTX exported successfully: {filepath}")
        return filepath
        
    except Exception as e:
        logger.error(f"Error exporting to PPTX: {str(e)}")
        raise


async def export_to_html(
    project_id: str,
    title: str,
    blocks: List[Dict[str, Any]],
    theme: str = "Default"
) -> str:
    """
    Export project to HTML format (for webpages).
    
    Returns:
        Path to generated HTML file
    """
    try:
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{project_id}_{timestamp}.html"
        filepath = os.path.join(settings.EXPORT_DIR, filename)
        
        # Render blocks
        renderer = get_renderer()
        rendered_blocks = renderer.render_blocks(blocks, theme)
        
        # Build HTML
        html_parts = [
            "<!DOCTYPE html>",
            "<html lang='en'>",
            "<head>",
            f"<title>{title}</title>",
            "<meta charset='UTF-8'>",
            "<meta name='viewport' content='width=device-width, initial-scale=1.0'>",
            "<style>",
            "body { font-family: Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; }",
            "h1 { color: #1a1a1a; }",
            "h2 { color: #333333; margin-top: 30px; }",
            ".columns { display: flex; gap: 20px; margin: 20px 0; }",
            ".column { flex: 1; }",
            "</style>",
            "</head>",
            "<body>",
            f"<h1>{title}</h1>"
        ]
        
        # Add rendered blocks
        for block in rendered_blocks:
            html_parts.append(block.get("html", ""))
        
        html_parts.extend(["</body>", "</html>"])
        
        # Write file
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(html_parts))
        
        logger.info(f"HTML exported successfully: {filepath}")
        return filepath
        
    except Exception as e:
        logger.error(f"Error exporting to HTML: {str(e)}")
        raise
