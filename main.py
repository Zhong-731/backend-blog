from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import get_settings

from routers.user import router as user_router
from routers.role import router as role_router
from routers.permission import router as perm_router

settings = get_settings()
def create_app() -> FastAPI:
  app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    swagger_ui_oauth2_redirect_url=None,
    swagger_ui_init_oauth=None
  )

  # 自定义 Swagger UI 配置，使用国内 CDN
  # app.swagger_ui_config = {
  #     "swagger_ui_parameters": {
  #         "syntaxHighlight": False
  #     }
  # }
  
  # 中间件
  app.add_middleware(
    CORSMiddleware,
    allow_origins = settings.cors_origins,
    allow_methods = ["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
    allow_credentials=True,  # 允许凭据（如 cookies）
  )

  # 注册路由
  app.include_router(user_router, prefix=settings.api_prefix)
  app.include_router(role_router, prefix=settings.api_prefix)
  app.include_router(perm_router, prefix=settings.api_prefix)

  # @app.get("/docs", include_in_schema=False)
  # async def custom_swagger_ui_html():
  #   return get_swagger_ui_html(
  #       openapi_url="/openapi.json",
  #       title="API Documentation",
  #       swagger_js_url="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js",
  #       swagger_css_url="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css",
  #   )

  @app.get('/health')
  async def health() -> dict:
    return { "message": "success", "status" : "ok", "code": "200"}
  
  return app


app = create_app()

# 兼容 uvicorn 命令行: uvicorn main:app --reload --port 8000

"""

兼容 uvicorn 命令行: uvicorn main:app --reload --port 8000

生成初始迁移
alembic revision --autogenerate -m "Initial migration"

应用迁移
alembic upgrade head
"""
