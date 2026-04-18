from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.config import get_settings

from routers.user import router as user_router
from routers.role import router as role_router
from routers.permission import router as perm_router
from routers.article import router as article_router

settings = get_settings()

# --- 可选：添加简单的请求日志/限流中间件 ---
# class ProcessTimeMiddleware(BaseHTTPMiddleware):
#     async def dispatch(self, request: Request, call_next):
#         start_time = time.time()
#         response = await call_next(request)
#         process_time = time.time() - start_time
#         response.headers["X-Process-Time"] = str(process_time)
#         return response


def create_app() -> FastAPI:
  app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    swagger_ui_oauth2_redirect_url=None,
    swagger_ui_init_oauth=None
  )


  
  # 中间件
  # 添加处理时间中间件
  # app.add_middleware(ProcessTimeMiddleware)

  app.add_middleware(
    CORSMiddleware,
    allow_origins = settings.cors_origins,
    allow_methods = ["GET", "POST", "PUT", "DELETE", "PATCH"],
    allow_headers=["*"],
    allow_credentials=True,  # 允许凭据（如 cookies）
  )

  # 注册路由
  app.include_router(user_router)
  app.include_router(role_router)
  app.include_router(perm_router)
  app.include_router(article_router)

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
