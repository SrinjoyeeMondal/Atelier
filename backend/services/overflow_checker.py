"""
Overflow checker service - validates that content fits template bounds.

This provides the "Content overflows export" warning functionality.
"""

from typing import Dict, Any, List
from loguru import logger


class OverflowChecker:
    """Checks if content overflows template boundaries"""
    
    def __init__(self):
        # Character limits per block type
        self.block_limits = {
            "heading": {"heading": 100, "body": 200},
            "text": {"heading": 80, "body": 500},
            "bullet-list": {"heading": 80, "bullets": 5, "bullet_length": 100},
            "three-column": {"heading": 80, "columns": 3, "column_body": 150},
            "hero": {"heading": 60, "body": 300, "ctaText": 30},
            "card": {"heading": 50, "body": 200}
        }
        
        # Slide/section limits
        self.slide_limits = {
            "presentation": {"max_blocks_per_slide": 5},
            "document": {"max_blocks_per_section": 10},
            "webpage": {"max_blocks_per_section": 8},
            "social": {"max_blocks_per_card": 3},
            "graphic": {"max_elements": 15}
        }
    
    def check_block_overflow(self, block: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check if a single block's content overflows.
        
        Returns:
            {
                "overflows": bool,
                "warnings": [list of warning messages],
                "suggestions": [list of suggestions to fix]
            }
        """
        block_type = block.get("type", "text")
        content = block.get("content", {})
        
        limits = self.block_limits.get(block_type, {})
        warnings = []
        suggestions = []
        
        # Check heading length
        if "heading" in content and "heading" in limits:
            heading = content["heading"] or ""
            if len(heading) > limits["heading"]:
                warnings.append(f"Heading too long ({len(heading)}/{limits['heading']} chars)")
                suggestions.append("Shorten the heading or split into title and subtitle")
        
        # Check body length
        if "body" in content and "body" in limits:
            body = content["body"] or ""
            if len(body) > limits["body"]:
                warnings.append(f"Body text too long ({len(body)}/{limits['body']} chars)")
                suggestions.append("Reduce text length or split into multiple blocks")
        
        # Check bullets
        if block_type == "bullet-list":
            bullets = content.get("bullets", [])
            if len(bullets) > limits.get("bullets", 5):
                warnings.append(f"Too many bullet points ({len(bullets)}/{limits['bullets']})")
                suggestions.append("Reduce number of bullets or split into multiple slides")
            
            for i, bullet in enumerate(bullets):
                if len(bullet) > limits.get("bullet_length", 100):
                    warnings.append(f"Bullet {i+1} too long ({len(bullet)} chars)")
                    suggestions.append(f"Shorten bullet point {i+1}")
        
        # Check columns
        if block_type == "three-column":
            columns = content.get("columns", [])
            if len(columns) > limits.get("columns", 3):
                warnings.append(f"Too many columns ({len(columns)}/{limits['columns']})")
            
            for i, col in enumerate(columns):
                body = col.get("body", "")
                if len(body) > limits.get("column_body", 150):
                    warnings.append(f"Column {i+1} text too long")
        
        return {
            "overflows": len(warnings) > 0,
            "warnings": warnings,
            "suggestions": suggestions
        }
    
    def check_project_overflow(
        self,
        blocks: List[Dict[str, Any]],
        content_type: str
    ) -> Dict[str, Any]:
        """
        Check overflow for entire project.
        
        Returns overall overflow status with per-block details.
        """
        limits = self.slide_limits.get(content_type, {})
        
        block_results = []
        overall_warnings = []
        
        # Check each block
        for block in blocks:
            result = self.check_block_overflow(block)
            if result["overflows"]:
                block_results.append({
                    "blockId": block.get("id"),
                    "blockType": block.get("type"),
                    "result": result
                })
        
        # Check overall project limits
        if content_type == "presentation":
            max_blocks = limits.get("max_blocks_per_slide", 5)
            # Group blocks by slide (would need slide info in real implementation)
            if len(blocks) > max_blocks * 10:  # Rough estimate
                overall_warnings.append("Too many blocks for presentation format")
        
        # Calculate total character count
        total_chars = sum(
            len(str(block.get("content", {})))
            for block in blocks
        )
        
        if total_chars > 50000:  # From config MAX_CHARACTERS
            overall_warnings.append(f"Total content too large ({total_chars}/50000 chars)")
        
        return {
            "overflows": len(block_results) > 0 or len(overall_warnings) > 0,
            "totalBlocks": len(blocks),
            "overflowingBlocks": len(block_results),
            "blockResults": block_results,
            "overallWarnings": overall_warnings,
            "totalCharacters": total_chars
        }
    
    def get_export_compatibility(
        self,
        blocks: List[Dict[str, Any]],
        content_type: str,
        export_format: str
    ) -> Dict[str, Any]:
        """
        Check if content is compatible with export format.
        Some formats have stricter limits.
        """
        overflow_check = self.check_project_overflow(blocks, content_type)
        
        format_specific_warnings = []
        
        if export_format == "pptx":
            # PowerPoint has strict limits
            if overflow_check["totalBlocks"] > 100:
                format_specific_warnings.append("PPTX export limited to 100 slides")
        
        elif export_format == "pdf":
            # PDF is more flexible but check page count
            estimated_pages = overflow_check["totalBlocks"] // 3
            if estimated_pages > 200:
                format_specific_warnings.append(f"PDF will be ~{estimated_pages} pages")
        
        return {
            "compatible": not overflow_check["overflows"],
            "warnings": overflow_check["overallWarnings"] + format_specific_warnings,
            "overflowDetails": overflow_check
        }


# Global checker instance
overflow_checker = OverflowChecker()


def get_overflow_checker() -> OverflowChecker:
    """Get the global overflow checker instance"""
    return overflow_checker
