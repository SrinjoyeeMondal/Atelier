from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from sqlalchemy.orm import Session
from loguru import logger

from models.project import ProjectResponse, ProjectStatus
from agents.router import agent_router
from db.database import get_db
from db.models import Project as DBProject
from datetime import datetime
import uuid


router = APIRouter()


def generate_full_content_task(project_id: str, db: Session):
    """
    Background task to generate full content from outline.
    This is the expensive operation that happens after outline approval.
    """
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            logger.error(f"Project {project_id} not found in background task")
            return
        
        # Update status to generating
        db_project.status = ProjectStatus.GENERATING
        db.commit()
        
        outline = db_project.outline
        customization = outline.get("customization", {})
        
        # Generate full content using specialist agent
        logger.info(f"Generating full content for project {project_id}")
        content = agent_router.generate_content(
            content_type=db_project.content_type,
            outline=outline,
            customization=customization
        )
        
        # Convert content blocks to database format
        blocks = content.get("blocks", [])
        
        # Update project with generated blocks
        db_project.blocks = blocks
        db_project.status = ProjectStatus.COMPLETED
        db_project.updated_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"Full content generated successfully for project {project_id}")
        
    except Exception as e:
        logger.error(f"Error generating full content: {str(e)}")
        db_project.status = ProjectStatus.FAILED
        db.commit()


@router.post("/{project_id}/generate", response_model=ProjectResponse)
async def generate_content(
    project_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Generate full content from the approved outline.
    This endpoint triggers the final generation step.
    
    Flow:
    1. User approves outline
    2. This endpoint is called
    3. Background task generates full content with blocks
    4. Returns immediately, generation happens in background
    """
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        if not db_project.outline:
            raise HTTPException(status_code=400, detail="No outline found. Generate outline first.")
        
        # Add background task for content generation
        background_tasks.add_task(generate_full_content_task, project_id, db)
        
        # Update status immediately
        db_project.status = ProjectStatus.GENERATING
        db_project.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_project)
        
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
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error triggering content generation: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_content(project_id: str, db: Session = Depends(get_db)):
    """
    Get the full content (blocks) for a project.
    Poll this endpoint to check generation status.
    """
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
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
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting content: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{project_id}/status")
async def get_generation_status(project_id: str, db: Session = Depends(get_db)):
    """
    Get the current generation status.
    Useful for polling during background generation.
    """
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        return {
            "projectId": project_id,
            "status": db_project.status,
            "hasOutline": db_project.outline is not None,
            "blockCount": len(db_project.blocks) if db_project.blocks else 0,
            "updatedAt": db_project.updated_at
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
