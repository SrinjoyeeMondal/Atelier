from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from loguru import logger

from models.block import BlockUpdate, BlockCreate
from db.database import get_db
from db.models import Project as DBProject
from datetime import datetime


router = APIRouter()


@router.get("/{project_id}/blocks")
async def get_blocks(project_id: str, db: Session = Depends(get_db)):
    """Get all blocks for a project"""
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        return {
            "projectId": project_id,
            "blocks": db_project.blocks or []
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting blocks: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/{project_id}/blocks/{block_id}")
async def update_block(
    project_id: str,
    block_id: str,
    block_update: BlockUpdate,
    db: Session = Depends(get_db)
):
    """
    Update a single block (content or style).
    
    This is the KEY pattern: PATCH on a single block so style edits 
    (background color, alignment) never trigger a full re-render or AI call.
    Content and style stay independently editable.
    """
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        blocks = db_project.blocks or []
        block_found = False
        
        # Find and update the specific block
        for block in blocks:
            if block.get("id") == block_id:
                block_found = True
                
                # Update content if provided
                if block_update.content is not None:
                    block["content"] = block_update.content.model_dump(exclude_none=True)
                
                # Update style if provided
                if block_update.style is not None:
                    if "style" not in block:
                        block["style"] = {}
                    block["style"].update(block_update.style.model_dump(exclude_none=True))
                
                break
        
        if not block_found:
            raise HTTPException(status_code=404, detail="Block not found")
        
        # Save updated blocks
        db_project.blocks = blocks
        db_project.updated_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"Block {block_id} updated for project {project_id}")
        
        return {"success": True, "block": block}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating block: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{project_id}/blocks")
async def create_block(
    project_id: str,
    block_create: BlockCreate,
    db: Session = Depends(get_db)
):
    """
    Create a new block in the project.
    Allows manual addition of blocks after generation.
    """
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        blocks = db_project.blocks or []
        
        # Generate new block ID
        new_id = f"block-{len(blocks) + 1}"
        new_block = {
            "id": new_id,
            "type": block_create.type,
            "content": block_create.content.model_dump(exclude_none=True),
            "style": block_create.style.model_dump() if block_create.style else {},
            "order": block_create.order if block_create.order is not None else len(blocks)
        }
        
        blocks.append(new_block)
        
        # Sort by order
        blocks.sort(key=lambda x: x.get("order", 0))
        
        db_project.blocks = blocks
        db_project.updated_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"Block created for project {project_id}")
        
        return {"success": True, "block": new_block}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating block: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{project_id}/blocks/{block_id}")
async def delete_block(
    project_id: str,
    block_id: str,
    db: Session = Depends(get_db)
):
    """Delete a block from the project"""
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        blocks = db_project.blocks or []
        original_count = len(blocks)
        
        # Remove block with matching ID
        blocks = [b for b in blocks if b.get("id") != block_id]
        
        if len(blocks) == original_count:
            raise HTTPException(status_code=404, detail="Block not found")
        
        db_project.blocks = blocks
        db_project.updated_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"Block {block_id} deleted from project {project_id}")
        
        return {"success": True, "message": "Block deleted"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting block: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{project_id}/blocks/reorder")
async def reorder_blocks(
    project_id: str,
    block_order: list[str],
    db: Session = Depends(get_db)
):
    """
    Reorder blocks by providing new order of block IDs.
    Useful for drag-and-drop reordering in the editor.
    """
    try:
        db_project = db.query(DBProject).filter(DBProject.id == project_id).first()
        
        if not db_project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        blocks = db_project.blocks or []
        
        # Create a map of block ID to block
        block_map = {b.get("id"): b for b in blocks}
        
        # Reorder blocks according to provided order
        reordered_blocks = []
        for i, block_id in enumerate(block_order):
            if block_id in block_map:
                block = block_map[block_id]
                block["order"] = i
                reordered_blocks.append(block)
        
        # Add any blocks not in the order list at the end
        for block in blocks:
            if block.get("id") not in block_order:
                block["order"] = len(reordered_blocks)
                reordered_blocks.append(block)
        
        db_project.blocks = reordered_blocks
        db_project.updated_at = datetime.utcnow()
        db.commit()
        
        logger.info(f"Blocks reordered for project {project_id}")
        
        return {"success": True, "blocks": reordered_blocks}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error reordering blocks: {str(e)}")
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
