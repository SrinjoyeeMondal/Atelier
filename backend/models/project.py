from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime
from .outline import OutlineWithCustomization
from .block import Block


class ProjectStatus(str):
    """Project status enumeration"""
    DRAFT = "draft"
    OUTLINE = "outline"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


class ProjectCreate(BaseModel):
    """Schema for creating a new project"""
    prompt: str = Field(..., min_length=1, max_length=5000)
    contentType: Literal["presentation", "document", "webpage", "social", "graphic"] = "presentation"
    config: dict = Field(default_factory=dict)


class ProjectBase(BaseModel):
    """Base project schema"""
    id: str
    userId: Optional[str] = None
    prompt: str
    contentType: str
    status: str = ProjectStatus.DRAFT
    createdAt: datetime
    updatedAt: datetime


class Project(ProjectBase):
    """Full project with outline and blocks"""
    outline: Optional[OutlineWithCustomization] = None
    blocks: List[Block] = Field(default_factory=list)
    config: dict = Field(default_factory=dict)
    
    class Config:
        from_attributes = True


class ProjectResponse(BaseModel):
    """Response schema for project"""
    id: str
    userId: Optional[str] = None
    prompt: str
    contentType: str
    status: str
    outline: Optional[OutlineWithCustomization] = None
    blocks: List[Block] = Field(default_factory=list)
    createdAt: datetime
    updatedAt: datetime


class GenerateRequest(BaseModel):
    """Request to generate content from prompt"""
    prompt: str = Field(..., min_length=1, max_length=5000)
    contentType: Literal["presentation", "document", "webpage", "social", "graphic"]
    config: dict = Field(default_factory=dict)


class PasteTextRequest(BaseModel):
    """Request to generate from pasted text"""
    text: str = Field(..., min_length=1)
    contentType: Literal["presentation", "document", "webpage", "social", "graphic"]
    config: dict = Field(default_factory=dict)


class TemplateRequest(BaseModel):
    """Request to generate from template"""
    templateId: str
    prompt: str = Field(..., min_length=1, max_length=5000)
    config: dict = Field(default_factory=dict)


class ImportRequest(BaseModel):
    """Request to import and enhance existing content"""
    source: Literal["file", "url"]
    content: str  # file path or URL
    enhancePrompt: Optional[str] = None
    contentType: Literal["presentation", "document", "webpage", "social", "graphic"]
