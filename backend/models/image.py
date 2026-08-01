from pydantic import BaseModel, Field
from typing import Optional, Literal


class ImageStyle(BaseModel):
    """Image style presets"""
    name: str
    token: str  # Style token passed to image generation API
    description: Optional[str] = None
    previewUrl: Optional[str] = None


class ImageGenerationRequest(BaseModel):
    """Request to generate an image"""
    prompt: str = Field(..., min_length=1, max_length=2000)
    style: str = "scene"  # Style token
    model: str = "auto-select"
    aspectRatio: Optional[str] = "16:9"
    quality: Literal["fast", "high"] = "fast"


class ImageGenerationResponse(BaseModel):
    """Response from image generation"""
    url: str
    prompt: str
    style: str
    model: str
    creditsUsed: int
    generatedAt: str


# Image model registry with credit costs
IMAGE_MODELS = {
    "auto-select": {"cost": 2, "tier": "everyone", "provider": "auto"},
    "flux-2-fast": {"cost": 2, "tier": "everyone", "provider": "replicate"},
    "gpt-image-mini-fast": {"cost": 2, "tier": "everyone", "provider": "openai"},
    "ideogram-3-flash": {"cost": 3, "tier": "everyone", "provider": "replicate"},
    "ideogram-4-turbo": {"cost": 10, "tier": "plus", "provider": "replicate"},
    "nano-banana-2-mini": {"cost": 34, "tier": "plus", "provider": "stability"},
}


# Image style presets
IMAGE_STYLES = [
    {"name": "Scene", "token": "scene", "description": "Realistic scene"},
    {"name": "Illustration", "token": "illustration", "description": "Digital illustration"},
    {"name": "Flat Line Art", "token": "flat-line-art", "description": "Minimalist line art"},
    {"name": "Watercolor", "token": "watercolor", "description": "Watercolor painting"},
    {"name": "Bauhaus", "token": "bauhaus", "description": "Bauhaus design"},
    {"name": "Neon Glow", "token": "neon-glow", "description": "Neon glowing effect"},
    {"name": "Liquid Glass", "token": "liquid-glass", "description": "Liquid glass effect"},
    {"name": "Photo", "token": "photo", "description": "Photorealistic"},
    {"name": "Abstract", "token": "abstract", "description": "Abstract art"},
    {"name": "3D Render", "token": "3d-render", "description": "3D rendered"},
]
