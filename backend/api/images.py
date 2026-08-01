from fastapi import APIRouter, HTTPException
from loguru import logger

from models.image import (
    ImageGenerationRequest,
    ImageGenerationResponse,
    IMAGE_MODELS,
    IMAGE_STYLES
)
from services.image_generation import generate_image
from datetime import datetime


router = APIRouter()


@router.post("/generate", response_model=ImageGenerationResponse)
async def generate_image_endpoint(request: ImageGenerationRequest):
    """
    Generate an image using the specified model and style.
    
    This routes to the appropriate image generation provider
    based on the model specified.
    """
    try:
        # Validate model
        if request.model not in IMAGE_MODELS:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid model. Supported models: {list(IMAGE_MODELS.keys())}"
            )
        
        model_info = IMAGE_MODELS[request.model]
        
        # TODO: Add tier checking when user auth is implemented
        # if model_info["tier"] == "plus" and not user.has_plus:
        #     raise HTTPException(status_code=403, detail="Plus tier required")
        
        logger.info(f"Generating image with model {request.model}, style {request.style}")
        
        # Generate image using service layer
        image_url = await generate_image(
            prompt=request.prompt,
            style=request.style,
            model=request.model,
            aspect_ratio=request.aspectRatio,
            quality=request.quality
        )
        
        return ImageGenerationResponse(
            url=image_url,
            prompt=request.prompt,
            style=request.style,
            model=request.model,
            creditsUsed=model_info["cost"],
            generatedAt=datetime.utcnow().isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating image: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/styles")
async def get_image_styles():
    """
    Get list of available image styles.
    These are style tokens that modify the image generation prompt.
    """
    return {
        "styles": IMAGE_STYLES
    }


@router.get("/models")
async def get_image_models():
    """
    Get list of available image generation models with their costs and requirements.
    This powers the model picker dropdown.
    """
    models_list = []
    for model_id, info in IMAGE_MODELS.items():
        models_list.append({
            "id": model_id,
            "name": model_id.replace("-", " ").title(),
            "cost": info["cost"],
            "tier": info["tier"],
            "provider": info["provider"]
        })
    
    return {
        "models": models_list,
        "tiers": {
            "everyone": "Available to all users",
            "plus": "Requires Plus subscription"
        }
    }


@router.post("/batch")
async def generate_images_batch(requests: list[ImageGenerationRequest]):
    """
    Generate multiple images in batch.
    Useful for generating all images for a presentation at once.
    """
    try:
        results = []
        total_credits = 0
        
        for req in requests:
            try:
                image_url = await generate_image(
                    prompt=req.prompt,
                    style=req.style,
                    model=req.model,
                    aspect_ratio=req.aspectRatio,
                    quality=req.quality
                )
                
                model_info = IMAGE_MODELS.get(req.model, IMAGE_MODELS["auto-select"])
                
                results.append({
                    "success": True,
                    "url": image_url,
                    "prompt": req.prompt,
                    "creditsUsed": model_info["cost"]
                })
                
                total_credits += model_info["cost"]
                
            except Exception as e:
                logger.error(f"Error in batch image generation: {str(e)}")
                results.append({
                    "success": False,
                    "error": str(e),
                    "prompt": req.prompt
                })
        
        return {
            "results": results,
            "totalCredits": total_credits,
            "successCount": sum(1 for r in results if r.get("success")),
            "failureCount": sum(1 for r in results if not r.get("success"))
        }
        
    except Exception as e:
        logger.error(f"Error in batch generation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
