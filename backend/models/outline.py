from pydantic import BaseModel, Field
from typing import List, Optional, Literal


class SlideOutline(BaseModel):
    """Outline for a single slide/section"""
    id: str
    heading: str
    bullets: List[str] = Field(default_factory=list)
    notes: Optional[str] = None


class OutlineBase(BaseModel):
    """Base outline structure"""
    title: str
    slides: List[SlideOutline]


class PresentationOutline(OutlineBase):
    """Outline specifically for presentations"""
    slideCount: int = Field(ge=1, le=50)
    style: str = "Classic"
    format: str = "16:9"
    language: str = "English"


class DocumentOutline(OutlineBase):
    """Outline for documents"""
    sectionCount: int = Field(ge=1, le=30)
    format: str = "Article"
    language: str = "English"


class WebpageOutline(BaseModel):
    """Outline for webpages"""
    title: str
    sectionCount: int = Field(ge=1, le=20)
    sections: List[SlideOutline]
    language: str = "English"


class SocialOutline(OutlineBase):
    """Outline for social media content"""
    slideCount: int = Field(ge=1, le=10)
    style: str = "Modern"
    size: Literal["Square 1:1", "Portrait 4:5", "Stories 9:16"] = "Square 1:1"
    language: str = "English"


class GraphicOutline(BaseModel):
    """Outline for graphics"""
    title: str
    designType: str  # "Infographic", "Poster", "Team Structure", etc.
    elements: List[dict[str, str]]
    palette: str = "Vibrant"
    aspectRatio: str = "16:9"
    imageCount: int = 1
    language: str = "English"


class OutlineCustomization(BaseModel):
    """Customization parameters that ride with the outline"""
    verbosity: Literal["Minimal", "Concise", "Detailed", "Extensive"] = "Concise"
    theme: str = "Indigo"
    imageSource: Literal["ai", "upload"] = "ai"
    artStyle: str = "Suggested"
    imageModel: str = "auto-select"


class OutlineWithCustomization(OutlineBase):
    """Full outline with customization parameters"""
    customization: OutlineCustomization = Field(default_factory=OutlineCustomization)
    contentType: str = "presentation"
    characterCount: int = 0


class OutlineUpdate(BaseModel):
    """Schema for updating an outline"""
    title: Optional[str] = None
    slides: Optional[List[SlideOutline]] = None
    customization: Optional[OutlineCustomization] = None
