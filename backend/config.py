from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # API Keys
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""
    REPLICATE_API_TOKEN: str = ""
    STABILITY_API_KEY: str = ""
    
    # Database
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/gamma_db"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # App Settings
    DEBUG: bool = True
    SECRET_KEY: str = "your-secret-key-here"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000"
    
    @property
    def allowed_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]
    
    # File Storage
    UPLOAD_DIR: str = "./uploads"
    EXPORT_DIR: str = "./exports"
    MAX_FILE_SIZE: int = 10485760  # 10MB
    
    # LLM Settings
    DEFAULT_LLM_PROVIDER: str = "openai"
    DEFAULT_LLM_MODEL: str = "gpt-4-turbo-preview"
    DEFAULT_IMAGE_MODEL: str = "flux-2-fast"
    
    # Generation Limits
    MAX_SLIDES: int = 50
    MAX_SECTIONS: int = 30
    MAX_CHARACTERS: int = 50000
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
