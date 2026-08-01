from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import AsyncGenerator
import json
import asyncio
from loguru import logger

from models.project import GenerateRequest, PasteTextRequest, ProjectResponse
from agents.router import agent_router
from db.database import get_db
from db.models import Project as DBProject
from models.project import ProjectStatus
import uuid
from datetime import datetime


router = APIRouter()


@router.post("/prompt", response_model=ProjectResponse)
async def generate_from_prompt(
    request: GenerateRequest,
    db: Session = Depends(get_db)
):
    """
    Generate content from a one-line prompt.
    This is the main 'Generate' entry point.
    
    Flow:
    1. Create project record
    2. Generate outline using specialist agent
    3. Return project with outline
    """
    try:
        # Create new project
        project_id = str(uuid.uuid4())
        db_project = DBProject(
            id=project_id,
            prompt=request.prompt,
            content_type=request.contentType,
            status=ProjectStatus.DRAFT,
            config=request.config,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(db_project)
        db.commit()
        
        # Generate outline using appropriate agent
        logger.info(f"Generating outline for project {project_id}, type: {request.contentType}")
        outline = agent_router.generate_outline(
            content_type=request.contentType,
            prompt=request.prompt,
            config=request.config
        )
        
        # Update project with outline
        db_project.outline = outline
        db_project.status = ProjectStatus.OUTLINE
        db_project.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_project)
        
        logger.info(f"Outline generated successfully for project {project_id}")
        
        return ProjectResponse(
            id=db_project.id,
            userId=db_project.user_id,
            prompt=db_project.prompt,
            contentType=db_project.content_type,
            status=db_project.status,
            outline=db_project.outline,
            blocks=db_project.blocks or [],
            createdAt=db_project.created_at,
            updatedAt=db_project.updated_at
        )
        
    except Exception as e:
        logger.error(f"Error generating from prompt: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/text", response_model=ProjectResponse)
async def generate_from_text(
    request: PasteTextRequest,
    db: Session = Depends(get_db)
):
    """
    Generate content from pasted text/notes/outline.
    Skips the research step and goes straight to structuring.
    """
    try:
        # Create new project
        project_id = str(uuid.uuid4())
        db_project = DBProject(
            id=project_id,
            prompt=f"From pasted text: {request.text[:100]}...",
            content_type=request.contentType,
            status=ProjectStatus.DRAFT,
            config=request.config,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(db_project)
        db.commit()
        
        # Generate outline from text
        logger.info(f"Generating from text for project {project_id}")
        outline = agent_router.generate_from_text(
            content_type=request.contentType,
            text=request.text,
            config=request.config
        )
        
        # Update project with outline
        db_project.outline = outline
        db_project.status = ProjectStatus.OUTLINE
        db_project.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_project)
        
        logger.info(f"Outline generated from text for project {project_id}")
        
        return ProjectResponse(
            id=db_project.id,
            userId=db_project.user_id,
            prompt=db_project.prompt,
            contentType=db_project.content_type,
            status=db_project.status,
            outline=db_project.outline,
            blocks=db_project.blocks or [],
            createdAt=db_project.created_at,
            updatedAt=db_project.updated_at
        )
        
    except Exception as e:
        logger.error(f"Error generating from text: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def generate_stream(request: GenerateRequest):
    """
    Stream outline generation using Server-Sent Events (SSE).
    Provides real-time feedback during generation.
    """
    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            yield f"data: {json.dumps({'status': 'started', 'message': 'Generating outline...'})}\n\n"
            await asyncio.sleep(0.1)
            
            # Generate outline
            outline = agent_router.generate_outline(
                content_type=request.contentType,
                prompt=request.prompt,
                config=request.config
            )
            
            yield f"data: {json.dumps({'status': 'outline_ready', 'outline': outline})}\n\n"
            yield f"data: {json.dumps({'status': 'completed'})}\n\n"
            
        except Exception as e:
            logger.error(f"Error in stream generation: {str(e)}")
            yield f"data: {json.dumps({'status': 'error', 'message': str(e)})}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@router.get("/types")
async def get_supported_types():
    """Get list of supported content types"""
    return {
        "types": agent_router.get_supported_types(),
        "configs": {
            "presentation": {
                "slideCount": {"type": "number", "default": 10, "min": 1, "max": 50},
                "style": {"type": "string", "default": "Classic", "options": ["Classic", "Modern", "Minimal"]},
                "format": {"type": "string", "default": "16:9", "options": ["16:9", "4:3"]},
                "language": {"type": "string", "default": "English"}
            },
            "document": {
                "sectionCount": {"type": "number", "default": 5, "min": 1, "max": 30},
                "format": {"type": "string", "default": "Article", "options": ["Article", "Report", "Guide"]},
                "language": {"type": "string", "default": "English"}
            },
            "webpage": {
                "sectionCount": {"type": "number", "default": 5, "min": 1, "max": 20},
                "language": {"type": "string", "default": "English"}
            },
            "social": {
                "slideCount": {"type": "number", "default": 5, "min": 1, "max": 10},
                "style": {"type": "string", "default": "Modern", "options": ["Modern", "Bold", "Minimal"]},
                "size": {"type": "string", "default": "Square 1:1", "options": ["Square 1:1", "Portrait 4:5", "Stories 9:16"]},
                "language": {"type": "string", "default": "English"}
            },
            "graphic": {
                "designType": {"type": "string", "default": "Infographic", "options": ["Infographic", "Poster", "Team Structure", "Invite", "Calendar", "Diagram", "Logo", "Social Post"]},
                "palette": {"type": "string", "default": "Vibrant", "options": ["Vibrant", "Pastel", "Monochrome", "Bold"]},
                "aspectRatio": {"type": "string", "default": "16:9", "options": ["16:9", "1:1", "4:5", "9:16"]},
                "imageCount": {"type": "number", "default": 1, "min": 0, "max": 10},
                "language": {"type": "string", "default": "English"}
            }
        }
    }
