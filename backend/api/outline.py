from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from loguru import logger

from models.outline import OutlineUpdate
from models.project import ProjectResponse
from db.database import get_db
from db.models import Project as DBProject
from datetime import datetime


router = APIRouter()


@router.get("/{project_id}", response_model=ProjectResponse)
async def get_outline(project_id: str, db: Session = Depends(get_db)):
    """
    Get the outline for a project.
    This is the editable outline stage before full generation.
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
        logger.error(f"Error getting outline: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/{project_id}", response_model=ProjectResponse)
async def update_outline(
    project_id: str,
    outline_update: OutlineUpdate,
    db: Session = Depends(get_db)
):
    """
    Update the outline before generating full content.
    This allows users to edit the AI-generated outline.
    
    This is the key pattern: editable outline stage before expensive full generation.
    """
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Update outline fields
        current_outline = db_project.outline or {}
        
        if outline_update.title is not None:
            current_outline["title"] = outline_update.title
        
        if outline_update.slides is not None:
            # Convert Pydantic models to dicts
            current_outline["slides"] = [
                slide.model_dump() for slide in outline_update.slides
            ]
        
        if outline_update.customization is not None:
            current_outline["customization"] = outline_update.customization.model_dump()
        
        # Calculate character count
        char_count = len(str(current_outline))
        current_outline["characterCount"] = char_count
        
        db_project.outline = current_outline
        db_project.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_project)
        
        logger.info(f"Outline updated for project {project_id}")
        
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
        logger.error(f"Error updating outline: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{project_id}/slides")
async def add_slide(
    project_id: str,
    slide_data: dict,
    db: Session = Depends(get_db)
):
    """
    Add a new slide/section to the outline.
    Supports the "+ Add slide" button functionality.
    """
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        outline = db_project.outline or {}
        slides = outline.get("slides", [])
        
        # Generate new slide ID
        new_id = f"slide-{len(slides) + 1}"
        new_slide = {
            "id": new_id,
            "heading": slide_data.get("heading", "New Slide"),
            "bullets": slide_data.get("bullets", []),
            "notes": slide_data.get("notes", "")
        }
        
        # Insert at specified position or append
        position = slide_data.get("position", len(slides))
        slides.insert(position, new_slide)
        
        outline["slides"] = slides
        outline["characterCount"] = len(str(outline))
        
        db_project.outline = outline
        db_project.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(db_project)
        
        logger.info(f"Slide added to project {project_id}")
        
        return {"success": True, "slide": new_slide}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding slide: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{project_id}/slides/{slide_id}")
async def delete_slide(
    project_id: str,
    slide_id: str,
    db: Session = Depends(get_db)
):
    """Delete a slide from the outline"""
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        outline = db_project.outline or {}
        slides = outline.get("slides", [])
        
        # Remove slide with matching ID
        slides = [s for s in slides if s.get("id") != slide_id]
        outline["slides"] = slides
        outline["characterCount"] = len(str(outline))
        
        db_project.outline = outline
        db_project.updated_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"Slide {slide_id} deleted from project {project_id}")
        
        return {"success": True, "message": "Slide deleted"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting slide: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
