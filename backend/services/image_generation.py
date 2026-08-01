"""
Image generation service with multi-provider abstraction.

This is the key abstraction layer mentioned in the PDF:
- One internal interface generate_image(prompt, style, model_id)
- Routes to whichever vendor API the model_id maps to
- Auto-select is a routing policy (cheapest/fastest)
- Cost gating via model_registry
"""

from typing import Optional
import replicate
import openai
from loguru import logger
import os
import httpx
import base64
from io import BytesIO

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False
    logger.warning("PIL/Pillow not available - Stability AI image processing disabled")

from config import settings
from models.image import IMAGE_MODELS


async def generate_image(
    prompt: str,
    style: str = "scene",
    model: str = "auto-select",
    aspect_ratio: Optional[str] = "16:9",
    quality: str = "fast"
) -> str:
    """
    Generate an image using the specified model and style.
    
    This is the unified interface that all image generation goes through.
    Adding a new provider is just a config change + a new provider function.
    
    Args:
        prompt: Image generation prompt
        style: Style token (appended to prompt)
        model: Model ID from IMAGE_MODELS registry
        aspect_ratio: Aspect ratio (16:9, 1:1, etc)
        quality: fast or high
    
    Returns:
        URL of the generated image
    """
    try:
        # Apply style to prompt
        styled_prompt = _apply_style_to_prompt(prompt, style)
        
        # Route to appropriate provider based on model
        if model == "auto-select":
            model = _select_best_model(quality)
        
        model_info = IMAGE_MODELS.get(model)
        if not model_info:
            raise ValueError(f"Unknown model: {model}")
        
        provider = model_info["provider"]
        
        logger.info(f"Generating image with {provider} model {model}")
        
        if provider == "replicate":
            return await _generate_replicate(styled_prompt, model, aspect_ratio)
        elif provider == "openai":
            return await _generate_openai(styled_prompt, model)
        elif provider == "stability":
            return await _generate_stability(styled_prompt, model)
        else:
            raise ValueError(f"Unsupported provider: {provider}")
    
    except Exception as e:
        logger.error(f"Error generating image: {str(e)}")
        raise


def _apply_style_to_prompt(prompt: str, style: str) -> str:
    """
    Apply style token to prompt.
    This is just a lookup table of style → prompt suffix.
    """
    style_suffixes = {
        "scene": "realistic scene photography",
        "illustration": "digital illustration, detailed artwork",
        "flat-line-art": "flat line art, minimalist design",
        "watercolor": "watercolor painting, artistic",
        "bauhaus": "bauhaus design, geometric shapes, bold colors",
        "neon-glow": "neon glow effect, vibrant colors, glowing edges",
        "liquid-glass": "liquid glass effect, translucent, glossy",
        "photo": "photorealistic, high detail, professional photography",
        "abstract": "abstract art, creative composition",
        "3d-render": "3D rendered, high quality CGI",
    }
    
    suffix = style_suffixes.get(style, "")
    if suffix:
        return f"{prompt}, {suffix}"
    return prompt


def _select_best_model(quality: str) -> str:
    """
    Auto-select routing policy: cheapest/fastest capable model for the request.
    """
    if quality == "high":
        # Use a better model for high quality
        return "ideogram-3-flash"
    else:
        # Use fastest/cheapest for fast generation
        return "flux-2-fast"


async def _generate_replicate(prompt: str, model: str, aspect_ratio: str) -> str:
    """Generate image using Replicate API"""
    try:
        # Initialize Replicate client
        os.environ["REPLICATE_API_TOKEN"] = settings.REPLICATE_API_TOKEN
        
        # Map model to Replicate model identifier
        model_mapping = {
            "flux-2-fast": "black-forest-labs/flux-schnell",
            "ideogram-3-flash": "ideogram-ai/ideogram-v2",
            "ideogram-4-turbo": "ideogram-ai/ideogram-v2-turbo",
        }
        
        replicate_model = model_mapping.get(model, model_mapping["flux-2-fast"])
        
        # Convert aspect ratio to dimensions
        dimensions = _aspect_ratio_to_dimensions(aspect_ratio)
        
        output = replicate.run(
            replicate_model,
            input={
                "prompt": prompt,
                "width": dimensions["width"],
                "height": dimensions["height"],
                "num_outputs": 1
            }
        )
        
        # Replicate returns a list of URLs
        if isinstance(output, list) and len(output) > 0:
            return output[0]
        return str(output)
        
    except Exception as e:
        logger.error(f"Replicate generation error: {str(e)}")
        raise


async def _generate_openai(prompt: str, model: str) -> str:
    """Generate image using OpenAI DALL-E API"""
    try:
        client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        
        response = client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1024x1024",
            quality="standard",
            n=1,
        )
        
        return response.data[0].url
        
    except Exception as e:
        logger.error(f"OpenAI generation error: {str(e)}")
        raise


async def _generate_stability(prompt: str, model: str) -> str:
    """Generate image using Stability AI REST API"""
    if not PIL_AVAILABLE:
        raise ValueError("Pillow is required for Stability AI. Install with: pip install pillow")
    
    try:
        url = "https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image"
        
        headers = {
            "Authorization": f"Bearer {settings.STABILITY_API_KEY}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        body = {
            "text_prompts": [
                {
                    "text": prompt,
                    "weight": 1
                }
            ],
            "cfg_scale": 7,
            "height": 1024,
            "width": 1024,
            "samples": 1,
            "steps": 30,
        }
        
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(url, json=body, headers=headers)
            response.raise_for_status()
            
            data = response.json()
            
            # Stability AI returns base64 encoded images
            for artifact in data.get("artifacts", []):
                if artifact.get("finishReason") == "CONTENT_FILTERED":
                    logger.warning("Image filtered by safety system")
                    raise ValueError("Image filtered by safety system")
                
                if artifact.get("base64"):
                    # Decode base64 image
                    image_data = base64.b64decode(artifact["base64"])
                    img = Image.open(BytesIO(image_data))
                    
                    # Save to uploads directory
                    filename = f"stability_{abs(hash(prompt))}.png"
                    filepath = os.path.join(settings.UPLOAD_DIR, filename)
                    img.save(filepath)
                    
                    return f"/uploads/{filename}"
            
            raise ValueError("No image generated")
        
    except Exception as e:
        logger.error(f"Stability AI generation error: {str(e)}")
        raise


def _aspect_ratio_to_dimensions(aspect_ratio: str) -> dict:
    """Convert aspect ratio string to width/height dimensions"""
    mappings = {
        "16:9": {"width": 1024, "height": 576},
        "1:1": {"width": 1024, "height": 1024},
        "4:5": {"width": 896, "height": 1120},
        "9:16": {"width": 576, "height": 1024},
        "4:3": {"width": 1024, "height": 768},
    }
    return mappings.get(aspect_ratio, mappings["16:9"])


async def download_and_save_image(url: str, filename: str) -> str:
    """
    Download an image from URL and save locally.
    Useful for caching externally generated images.
    """
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            response.raise_for_status()
            
            filepath = os.path.join(settings.UPLOAD_DIR, filename)
            with open(filepath, "wb") as f:
                f.write(response.content)
            
            return f"/uploads/{filename}"
    
    except Exception as e:
        logger.error(f"Error downloading image: {str(e)}")
        raise
