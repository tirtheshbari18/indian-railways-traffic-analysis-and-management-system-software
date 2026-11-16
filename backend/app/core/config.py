import os
from typing import List

class Settings:
    PROJECT_NAME: str = "Indian Railways Traffic Analysis and Management Platform"
    PROJECT_VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Database config: defaults to SQLite for immediate execution, supports PostgreSQL
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./data/indian_railways_traffic.db"
    )
    
    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "*"
    ]

    SECRET_KEY: str = os.getenv("SECRET_KEY", "indian-railways-traffic-management-secret-key-2026")

settings = Settings()
