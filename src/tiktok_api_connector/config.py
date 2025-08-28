from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    mesh_bearer_secret: Optional[str] = None
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()