import os
from functools import lru_cache


class Settings():
  "全局配置"

  app_name: str = 'blogAPI'
  environment: str = os.getenv("ENVIRONMENT", "development")


  # TODO 数据库配置
  db_url: str = os.getenv(
    "DB_URL",
    f"sqlite+aiosqlite:///./database.db"
    )

  # TODO JWT配置
  jwt_secret_key: str = os.getenv("JWT_SECRET_KEY", "change-me")
  jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
  access_token_expires_minutes: int = int(os.getenv("ACCESS_TOKEN_MIN", "300"))
  refresh_token_expires_minutes: int = int(os.getenv("REFRESH_TOKEN_MIN", "100800")) 

  # TODO api配置
  api_prefix: str = "/dev-api"
  cors_origins: list[str] = [
    "http://localhost:5173",  # Vue开发服务器
    "http://127.0.0.1:5173",
  ]

@lru_cache
def get_settings() -> Settings:
  return Settings()