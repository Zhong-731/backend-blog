from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base
from typing import AsyncGenerator

from core.config import get_settings

settings = get_settings()

# 数据库引擎
engine = create_async_engine(settings.db_url, pool_pre_ping=True, future=True)
# 异步会话工厂
AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
# 基类
Base = declarative_base()

async def get_db() -> AsyncGenerator[AsyncSession, None]:
  async with AsyncSessionLocal() as session:
    yield session

# 导出async_session用于脚本和测试
async_session = AsyncSessionLocal