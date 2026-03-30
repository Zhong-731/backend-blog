from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone
from typing import Optional, Dict
import logging

from core.security import verify_password  # 建议使用 bcrypt/argon2
from core.exceptions import AuthenticationError, AccountDisabledError
from schemas.user import User


# 配置日志
logger = logging.getLogger(__name__)

# ---------- 用户 CRUD ----------
async def login(db: AsyncSession, mobile: str, password: str) -> Optional[Dict]:
  '''
  用户登录

  Args:
      db: 数据库会话
      mobile: 手机号
      password: 密码 （明文）

  Returns:

      登录成功返回用户信息字典，失败返回 None

  Raises:
        AuthenticationError: 认证失败（手机号或密码错误）
        AccountDisabledError: 账户已被禁用
  '''
  query = select(User).where(User.mobile == mobile)
  res = await db.execute(query)
  user = res.scalar_one_or_none()

  if not user:
    logger.warning(f'登录失败 - 用户不存在：mobile={mobile}')
    raise AuthenticationError("手机号或密码错误")

  if not user.is_active:
    logger.warning(f'登录失败 - 账户已禁用：user_id={user.id}')
    raise AccountDisabledError("账户已被禁用，请联系管理员")
  
  if not verify_password(password, user.password_hash):
    logger.warning(f"登录失败 - 密码错误: user_id={user.id}")
    # await _record_login_failure(db, user.id)
    raise AuthenticationError("手机号或密码错误")

  # 更新登录信息
  user.last_login = datetime.now(timezone.utc)
  await db.commit()
  await db.refresh(user)

  return 

# async def register(db: AsyncSession, mobile:str, password: str):