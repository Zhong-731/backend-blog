from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone
from typing import Optional, Dict, List 
import logging

from core.security import hash_password, verify_password, create_token_pair, verify_token  # 建议使用 bcrypt/argon2
from core.exceptions import AuthenticationError, AccountDisabledError, UserAlreadyExistsError, UserNotFoundError
from models.user import User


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

  if user is None:
    logger.warning(f'登录失败 - 用户不存在：mobile={mobile}')
    raise AuthenticationError("手机号或密码错误")

  if user.is_active is False:
    logger.warning(f'登录失败 - 账户已禁用：user_id={user.id}')
    raise AccountDisabledError("账户已被禁用，请联系管理员")
  
  if not verify_password(password, str(user.password_hash)):
    logger.warning(f"登录失败 - 密码错误: user_id={user.id}")
    # await _record_login_failure(db, user.id)
    raise AuthenticationError("手机号或密码错误")

  # 更新登录信息
  user.last_login = datetime.now(timezone.utc)
  user.login_count = (user.login_count or 0) + 1
  await db.commit()
  await db.refresh(user)

  # 生成双Token
  token_pair = create_token_pair(user_id=user.id, mobile=user.mobile)

  logger.info(f"登录成功：user_id={user.id}, mobile={mobile}")

  return {
        "access_token": token_pair.access_token,
        "refresh_token": token_pair.refresh_token,
        "token_type": token_pair.token_type,
        "expires_in": token_pair.expires_in
      }

async def register(
    db: AsyncSession,
    mobile: str,
    password: str,
    username: Optional[str] = None,
    email: Optional[str] = None,
    nickname: Optional[str] = None,
    role_ids: Optional[List[int]] = None
) -> Dict:
  '''
    用户注册

    Args:
        db: 数据库会话
        mobile: 手机号
        password: 密码（明文）
        username: 用户名（可选）
        email: 邮箱（可选）
        nickname: 昵称（可选）
        role_ids: 角色 ID 列表（可选，默认普通用户）

    Returns:
        注册成功返回用户信息字典

    Raises:
        UserAlreadyExistsError: 手机号已注册
        PasswordWeakError: 密码强度不足
        ValidationError: 参数验证失败
    '''
  # 检查手机号是否已存在
  res = await db.execute(
    select(User).where(User.mobile == mobile)
  )

  existing_user = res.scalar_one_or_none()

  if existing_user is not None:
    logger.warning(f'注册失败 - 手机号已注册：{mobile}')
    raise UserAlreadyExistsError('该手机号已注册')
  
  # 检查邮箱是否已存在
  if email:
    email_res = await db.execute(
      select(User).where(User.email == email)
    )
    if email_res.scalar_one_or_none():
      logger.warning(f"注册失败 - 邮箱已注册：{email}")
      raise UserAlreadyExistsError('该邮箱已注册')
    
  if not username:
    username = f"user_{mobile}"
  if not nickname:
    nickname = f"小喵{mobile}"

  password_hash = hash_password(password)

  # 默认角色
  if role_ids is None:
    role_ids = [1]

  # 创建用户
  new_user = User(
    mobile=mobile,
    username=username,
    email=email,
    password_hash=password_hash,
    nickname=nickname,
    is_active=True,
    is_admin=False,
    role_ids=role_ids,
    login_count=0
  )

  db.add(new_user)
  await db.commit()
  await db.refresh(new_user)

  logger.info(f"注册成功：user_id={new_user.id}, mobile={mobile}")

  return {
    "id": new_user.id,
    "mobile": new_user.mobile,
    "username": new_user.username,
    "email": new_user.email,
    "nickname": new_user.nickname,
    "is_active": bool(new_user.is_active),
    "role_ids": new_user.role_ids or [],
    "created_at": new_user.created_at.isoformat() if new_user.created_at else None
  }
  

async def get_current_user(db: AsyncSession, token: str) -> Dict:
    '''
    通过 Token 获取当前登录用户基本信息

    Args:
        db: 数据库会话
        token: Access Token

    Returns:
        用户信息字典

    Raises:
        AuthenticationError: Token 无效或已过期
        UserNotFoundError: 用户不存在
        AccountDisabledError: 账户已被禁用
    '''
    # 1. 验证 Token
    token_data = verify_token(token, token_type="access")
    if token_data is None:
        logger.warning(f'获取用户信息失败 - Token 无效')
        raise AuthenticationError("Token 无效或已过期")

    # 2. 从 Token 中获取用户 ID
    user_id = token_data.user_id

    # 3. 查询用户信息
    query = select(User).where(User.id == user_id)
    res = await db.execute(query)
    user = res.scalar_one_or_none()

    if user is None:
        logger.warning(f'获取用户信息失败 - 用户不存在：user_id={user_id}')
        raise UserNotFoundError("用户不存在")

    if user.is_active is False:
        logger.warning(f'获取用户信息失败 - 账户已禁用：user_id={user_id}')
        raise AccountDisabledError("账户已被禁用，请联系管理员")

    logger.info(f"获取用户信息成功：user_id={user_id}")

    return {
        "id": user.id,
        "mobile": user.mobile,
        "username": user.username,
        "email": user.email,
        "nickname": user.nickname,
        "avatar": user.avatar,
        "is_active": bool(user.is_active),
        "is_admin": bool(user.is_admin),
        "role_ids": user.role_ids or [],
        "last_login": user.last_login.isoformat() if user.last_login else None,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "updated_at": user.updated_at.isoformat() if user.updated_at else None
    }


async def update_password(db: AsyncSession,token: str,old_password: str,new_password: str) -> bool:
  '''
    修改用户密码
    Args:
        db: 数据库会话
        token: Access Token
        old_password: 旧密码（明文）
        new_password: 新密码（明文）

    Raises:
        AuthenticationError: Token 无效或旧密码错误
        UserNotFoundError: 用户不存在
        AccountDisabledError: 账户已被禁用
  '''
  token_data = verify_token(token, token_type='access')
  if token_data is None:
    logger.warning(f'修改密码失败 - Token 无效')
    raise AuthenticationError('Token 无效或已过期')
  
  user_id = token_data.user_id

  res = await db.execute(select(User).where(User.id == user_id))
  user = res.scalar_one_or_none()

  if user is None:
    logger.warning(f'修改密码失败-用户不存在：user_id={user_id}')
    raise UserNotFoundError('用户不存在')
  
  if user.is_active is False:
    raise AccountDisabledError('账户已被禁用')

  if not verify_password(old_password, str(user.password_hash)):
    logger.warning(f'修改密码失败-旧密码错误: user_id={user_id}')
    raise AuthenticationError('旧密码错误')
  
  user.password_hash = hash_password(new_password)
  user.updated_at = datetime.now(timezone.utc) 

  await db.commit()
  await db.refresh(user)

  return True

