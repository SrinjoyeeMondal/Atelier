from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from loguru import logger
import os

from db.database import get_db
from db.models import Project as DBProject
from services.export_service import export_to_pdf, export_to_pptx
from config import settings


router = APIRouter()


@router.post("/{project_id}/pdf")
async def export_pdf(
    project_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Export project to PDF format.
    Returns a file path that can be downloaded.
    """
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        if not db_project.blocks:
            raise HTTPException(status_code=400, detail="No content to export")
        
        logger.info(f"Exporting project {project_id} to PDF")
        
        # Generate PDF
        pdf_path = await export_to_pdf(
            project_id=project_id,
            title=db_project.outline.get("title", "Untitled") if db_project.outline else "Untitled",
            blocks=db_project.blocks,
            theme=db_project.outline.get("customization", {}).get("theme", "Default") if db_project.outline else "Default"
        )
        
        return {
            "success": True,
            "format": "pdf",
            "path": pdf_path,
            "downloadUrl": f"/api/export/download/{os.path.basename(pdf_path)}"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting to PDF: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{project_id}/pptx")
async def export_pptx(
    project_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Export project to PowerPoint (PPTX) format.
    Returns a file path that can be downloaded.
    """
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        if not db_project.blocks:
            raise HTTPException(status_code=400, detail="No content to export")
        
        if db_project.content_type != "presentation":
            raise HTTPException(
                status_code=400,
                detail="PPTX export only available for presentations"
            )
        
        logger.info(f"Exporting project {project_id} to PPTX")
        
        # Generate PPTX
        pptx_path = await export_to_pptx(
            project_id=project_id,
            title=db_project.outline.get("title", "Untitled") if db_project.outline else "Untitled",
            blocks=db_project.blocks,
            theme=db_project.outline.get("customization", {}).get("theme", "Default") if db_project.outline else "Default"
        )
        
        return {
            "success": True,
            "format": "pptx",
            "path": pptx_path,
            "downloadUrl": f"/api/export/download/{os.path.basename(pptx_path)}"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error exporting to PPTX: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/download/{filename}")
async def download_file(filename: str):
    """
    Download an exported file.
    Serves files from the exports directory.
    """
    try:
        file_path = os.path.join(settings.EXPORT_DIR, filename)
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        # Determine media type
        media_type = "application/octet-stream"
        if filename.endswith(".pdf"):
            media_type = "application/pdf"
        elif filename.endswith(".pptx"):
            media_type = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
        
        return FileResponse(
            path=file_path,
            media_type=media_type,
            filename=filename
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading file: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{project_id}/formats")
async def get_available_formats(project_id: str, db: Session = Depends(get_db)):
    """
    Get list of available export formats for a project.
    Different content types support different export formats.
    """
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        formats = {
            "presentation": ["pdf", "pptx"],
            "document": ["pdf"],
            "webpage": ["pdf", "html"],
            "social": ["png", "pdf"],
            "graphic": ["png", "pdf", "svg"]
        }
        
        available = formats.get(db_project.content_type, ["pdf"])
        
        return {
            "contentType": db_project.content_type,
            "availableFormats": available
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting available formats: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
