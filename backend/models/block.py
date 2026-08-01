from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List, Literal
from datetime import datetime


class BlockStyle(BaseModel):
    """Style configuration for a content block"""
    layout: str = "default"  # "default", "image-right", "image-left", "full-width"
    backgroundColor: str = "default"
    fullBleed: bool = False
    contentAlignment: Literal["top", "center", "bottom"] = "center"
    contentWidth: Literal["M", "L"] = "L"
    accentImage: Optional[str] = None
    backdrop: Optional[str] = None


class BlockContent(BaseModel):
    """Content data for a block - structure varies by block type"""
    heading: Optional[str] = None
    body: Optional[str] = None
    bullets: Optional[List[str]] = None
    columns: Optional[List[Dict[str, str]]] = None
    imageUrl: Optional[str] = None
    imageAlt: Optional[str] = None
    chartData: Optional[Dict[str, Any]] = None
    code: Optional[str] = None
    language: Optional[str] = None


class Block(BaseModel):
    """A single content block (slide/section)"""
    id: str
    type: str = "text"  # "heading", "text", "bullet-list", "image", "three-column", "chart", "code"
    content: BlockContent
    style: BlockStyle = Field(default_factory=BlockStyle)
    order: int = 0


class BlockUpdate(BaseModel):
    """Schema for updating a block"""
    content: Optional[BlockContent] = None
    style: Optional[BlockStyle] = None


class BlockCreate(BaseModel):
    """Schema for creating a new block"""
    type: str
    content: BlockContent
    style: Optional[BlockStyle] = None
    order: Optional[int] = 0
