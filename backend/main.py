from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from loguru import logger
import os

from config import settings
from api import generate, outline, content, blocks, images, export as export_api
from db.database import engine, Base

# Create tables
Base.metadata.create_all(bind=engine)

# Create necessary directories
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
os.makedirs(settings.EXPORT_DIR, exist_ok=True)

app = FastAPI(
    title="Gamma API",
    description="AI-powered content generation API",
    version="1.0.0",
    debug=settings.DEBUG
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static directories
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")
app.mount("/exports", StaticFiles(directory=settings.EXPORT_DIR), name="exports")

# Include routers
app.include_router(generate.router, prefix="/api/generate", tags=["generate"])
app.include_router(outline.router, prefix="/api/outline", tags=["outline"])
app.include_router(content.router, prefix="/api/content", tags=["content"])
app.include_router(blocks.router, prefix="/api/blocks", tags=["blocks"])
app.include_router(images.router, prefix="/api/images", tags=["images"])
app.include_router(export_api.router, prefix="/api/export", tags=["export"])


@app.get("/")
async def root():
    return {
        "message": "Gamma API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
