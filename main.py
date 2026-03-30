from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import get_settings





settings = get_settings()
def create_app() -> FastAPI:
  app = FastAPI(title=settings.app_name, version="0.1.0")

  # 中间件
  app.add_middleware(
    CORSMiddleware,
    allow_origins = settings.cors_origins,
    allow_methods = ["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
    allow_credentials=True,  # 允许凭据（如 cookies）
  )

  @app.get('/health')
  async def health() -> dict:
    return { "message": "success", "status" : "ok", "code": "200"}
  
  return app


app = create_app()

# 兼容 uvicorn 命令行: uvicorn main:app --reload --port 8000

"""

兼容 uvicorn 命令行: uvicorn app.main:app --reload --port 8000

生成初始迁移
alembic revision --autogenerate -m "Initial migration"

应用迁移
alembic upgrade head
"""
