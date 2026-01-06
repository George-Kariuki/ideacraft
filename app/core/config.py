import os
from typing import List

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./ideatecraft.db")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15"))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "14"))
REFRESH_TOKEN_PEPPER = os.getenv("REFRESH_TOKEN_PEPPER", "change-me-in-production")

cors_origins_str = os.getenv("CORS_ORIGINS", "*")
CORS_ORIGINS: List[str] = (
    cors_origins_str.split(",") if cors_origins_str != "*" else ["*"]
)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
MEILI_URL = os.getenv("MEILI_URL", "http://localhost:7700")
MEILI_MASTER_KEY = os.getenv("MEILI_MASTER_KEY", "masterKey")

DB_AUTO_CREATE = os.getenv("DB_AUTO_CREATE", "false").lower() == "true"

