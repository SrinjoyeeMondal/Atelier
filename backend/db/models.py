"""
Database models (SQLAlchemy ORM).

The projects table stores:
- outline JSON: the editable outline structure
- blocks JSON: the generated content blocks
- status: tracking generation progress
- user_id: for multi-user support
"""

from sqlalchemy import Column, String, DateTime, JSON, Text, Integer
from sqlalchemy.sql import func
from datetime import datetime

from db.database import Base


class Project(Base):
    """
    Main project table.
    
    Stores both the outline and the generated blocks as JSON,
    following the pattern from the PDF where outline and content
    are separate stages with independent editing.
    """
    __tablename__ = "projects"
    
    # Primary key
    id = Column(String(36), primary_key=True, index=True)
    
    # User relationship (optional - for multi-user support)
    user_id = Column(String(36), nullable=True, index=True)
    
    # Content metadata
    prompt = Column(Text, nullable=False)
    content_type = Column(String(50), nullable=False, index=True)
    # content_type: "presentation", "document", "webpage", "social", "graphic"
    
    # Generation status
    status = Column(String(20), nullable=False, default="draft", index=True)
    # status: "draft", "outline", "generating", "completed", "failed"
    
    # Configuration used for generation
    config = Column(JSON, nullable=True)
    
    # Outline JSON - the editable outline stage
    # This is the key pattern: make the outline editable BEFORE expensive generation
    outline = Column(JSON, nullable=True)
    # Structure: {title, slides: [{id, heading, bullets}], customization: {...}}
    
    # Generated blocks JSON - the final content
    # Separate from outline so content/style edits don't trigger regeneration
    blocks = Column(JSON, nullable=True)
    # Structure: [{id, type, content: {...}, style: {...}, order}]
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<Project(id={self.id}, type={self.content_type}, status={self.status})>"


class User(Base):
    """
    User table for authentication and tier management.
    Optional - implement when adding user auth.
    """
    __tablename__ = "users"
    
    id = Column(String(36), primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    
    # User tier for credit/feature gating
    tier = Column(String(20), default="everyone", nullable=False)
    # tier: "everyone", "plus", "enterprise"
    
    # Credit balance
    credits = Column(Integer, default=100, nullable=False)
    
    # Account status
    is_active = Column(String(20), default="active", nullable=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, tier={self.tier})>"


class GenerationLog(Base):
    """
    Log table for tracking generation events and costs.
    Useful for analytics and billing.
    """
    __tablename__ = "generation_logs"
    
    id = Column(String(36), primary_key=True, index=True)
    user_id = Column(String(36), nullable=True, index=True)
    project_id = Column(String(36), nullable=False, index=True)
    
    # What was generated
    operation = Column(String(50), nullable=False)
    # operation: "outline", "content", "image", "export"
    
    # Provider/model used
    provider = Column(String(50), nullable=True)
    model = Column(String(100), nullable=True)
    
    # Cost tracking
    credits_used = Column(Integer, default=0, nullable=False)
    
    # Performance metrics
    duration_ms = Column(Integer, nullable=True)
    
    # Result status
    status = Column(String(20), nullable=False)
    # status: "success", "failed", "partial"
    
    error_message = Column(Text, nullable=True)
    
    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<GenerationLog(id={self.id}, operation={self.operation}, status={self.status})>"


class Template(Base):
    """
    Template table for storing reusable templates.
    Optional - for "Create from template" feature (Phase 3).
    """
    __tablename__ = "templates"
    
    id = Column(String(36), primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    # Template metadata
    content_type = Column(String(50), nullable=False, index=True)
    category = Column(String(100), nullable=True, index=True)
    
    # Template structure
    outline_template = Column(JSON, nullable=False)
    blocks_template = Column(JSON, nullable=True)
    
    # Popularity metrics
    usage_count = Column(Integer, default=0, nullable=False)
    
    # Visibility
    is_public = Column(String(20), default="public", nullable=False)
    created_by = Column(String(36), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<Template(id={self.id}, name={self.name}, type={self.content_type})>"


class Export(Base):
    """
    Export table for tracking exported files.
    Useful for cleanup and download tracking.
    """
    __tablename__ = "exports"
    
    id = Column(String(36), primary_key=True, index=True)
    project_id = Column(String(36), nullable=False, index=True)
    user_id = Column(String(36), nullable=True, index=True)
    
    # Export details
    format = Column(String(20), nullable=False)
    # format: "pdf", "pptx", "html", "png"
    
    file_path = Column(String(500), nullable=False)
    file_size_bytes = Column(Integer, nullable=True)
    
    # Download tracking
    download_count = Column(Integer, default=0, nullable=False)
    last_downloaded_at = Column(DateTime, nullable=True)
    
    # Expiration for cleanup
    expires_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<Export(id={self.id}, format={self.format}, project_id={self.project_id})>"
