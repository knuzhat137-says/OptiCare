from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str
    SUPABASE_URL: str
    SUPABASE_KEY: str
    
    # JWT
    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    
    # Exotel
    EXOTEL_SID: str
    EXOTEL_API_KEY: str
    EXOTEL_API_TOKEN: str
    EXOTEL_SENDER_ID: str
    EXOTEL_BASE_URL: str = "https://api.exotel.com/v1"
    
    # Google Maps
    GOOGLE_MAPS_API_KEY: str
    
    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"
    
    # App
    APP_NAME: str = "OptiCare AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    @property
    def allowed_origins_list(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",")]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
