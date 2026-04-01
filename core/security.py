from fastapi import HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from passlib.context import CryptContext
from typing import Optional, Dict, Any, Set
from datetime import datetime, timedelta, timezone
import jwt
from jwt import PyJWTError, ExpiredSignatureError, InvalidTokenError
import uuid

from schemas.token import TokenData, TokenPair
from core.config import get_settings
# ==================== 导入配置 ====================

settings = get_settings()

"""
密码安全模块
使用 bcrybt 进行密码哈希和验证
"""

# 密码加密上下文配置
pwd_context = CryptContext(
  schemes=["bcrypt"],  # 使用 bcrypt 算法
  deprecated="auto",    # 自动处理废弃的哈希方案
  bcrypt__rounds=12     # 加密轮数，越高越安全但越慢
)

def hash_password(password: str)-> str:
  """
    密码加密
    
    Args:
        password: 明文密码
    
    Returns:
        加密后的密码哈希值
  """
  return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str ) -> bool:
  """
    验证密码
    
    Args:
        plain_password: 明文密码
        hashed_password: 已加密的密码哈希
    
    Returns:
        验证成功返回 True，失败返回 False
    """
  try:
    return pwd_context.verify(plain_password, hashed_password)
  except Exception:
    return False
  

"""
Token 安全模块
使用双Token机制
"""
# 内存中的 Token 黑名单（进程重启后清空）
_token_blacklist: Set[str] = set()


def create_token(
  user_id: int,
  mobile: str,
  token_type: str = "access",
  expires_delta: Optional[timedelta] = None
) -> Dict[str, Any]:
  """
    创建 JWT Token
    
    Args:
        user_id: 用户 ID
        mobile: 手机号
        token_type: Token 类型 ("access" 或 "refresh")
        expires_delta: 过期时间增量
    
    Returns:
        包含 token 和过期时间的字典
    """
  # 设置过期时间
  if expires_delta is None:
        if token_type == "access":
            expires_delta = timedelta(minutes=settings.access_token_expires_minutes)
        else:
            expires_delta = timedelta(minutes=settings.refresh_token_expires_minutes)
  
  expire = datetime.now(timezone.utc) + expires_delta

  jti = str(uuid.uuid4())

  payload = {
      "sub": str(user_id),
      "mobile": mobile,
      "token_type": token_type,
      "jti": jti,
      "exp": expire,
      "iat": datetime.now(timezone.utc)
  }

  token = jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
  
  return {
      "token": token,
      "expires_at": expire,
      "expires_in": int(expires_delta.total_seconds()),
      "jti": jti
  }

def create_token_pair(user_id: int, mobile: str) -> TokenPair:
    """创建双 Token 对"""
    access_data = create_token(user_id, mobile, token_type="access")
    refresh_data = create_token(user_id, mobile, token_type="refresh")
    
    return TokenPair(
        access_token=access_data["token"],
        refresh_token=refresh_data["token"],
        token_type="Bearer",
        expires_in=access_data["expires_in"]
    )

def verify_token(token: str, token_type: str = "access") -> Optional[TokenData]:
    """
    验证 Token
    
    Args:
        token: JWT Token
        token_type: 期望的 Token 类型
    
    Returns:
        验证成功返回 TokenData，失败返回 None
    """
    try:
        # 检查 Token 是否在黑名单中
        if is_token_blacklisted(token):
            return None
        
        # 解码 Token
        payload = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        
        # 验证 Token 类型
        if payload.get("token_type") != token_type:
            return None
        
        return TokenData(
            user_id=int(payload["sub"]),
            mobile=payload["mobile"],
            token_type=payload["token_type"],
            jti=payload["jti"],
            exp=datetime.fromtimestamp(payload["exp"], tz=timezone.utc)
        )
    except ExpiredSignatureError:
        # Token 已过期
        return None
    except InvalidTokenError:
        # Token 无效
        return None
    except Exception:
        return None
    
def refresh_access_token(refresh_token: str) -> Optional[TokenPair]:
    """
    使用 Refresh Token 刷新 Access Token
    
    核心安全机制：Refresh Token 一次性使用
    刷新后立即将旧 Refresh Token 加入黑名单
    """
    # 验证 Refresh Token
    token_data = verify_token(refresh_token, token_type="refresh")
    if token_data is None:
        return None
    
    # 将旧 Refresh Token 加入黑名单（防止重用）
    blacklist_token(refresh_token, token_data.jti, token_data.exp)
    
    # 生成新的 Token 对
    return create_token_pair(token_data.user_id, token_data.mobile)

def blacklist_token(token: str, jti: str, exp: datetime) -> None:
    """
    将 Token 加入内存黑名单
    
    Args:
        token: JWT Token
        jti: Token 唯一标识
        exp: Token 过期时间
    """
    _token_blacklist.add(jti)
    
    # 可选：定期清理过期的黑名单记录（简单实现）
    # 生产环境建议使用定时任务或 Redis 自动过期
    _cleanup_blacklist()


def is_token_blacklisted(token: str) -> bool:
    """检查 Token 是否在黑名单中"""
    try:
        payload = jwt.decode(
            token, 
            settings.jwt_secret_key, 
            algorithms=[settings.jwt_algorithm], 
            options={"verify_exp": False}
        )
        jti = payload.get("jti")
        return jti in _token_blacklist
    except Exception:
        return False


def _cleanup_blacklist() -> None:
    """清理过期的黑名单记录（简单实现，避免内存无限增长）"""
    # 限制黑名单最大数量，超过则清空（简单策略）
    if len(_token_blacklist) > 10000:
        _token_blacklist.clear()


def revoke_token(token: str) -> None:
    """
    撤销 Token（用户登出时使用）
    
    Args:
        token: 要撤销的 Token
    """
    try:
        payload = jwt.decode(
            token, 
            settings.jwt_secret_key, 
            algorithms=[settings.jwt_algorithm], 
            options={"verify_exp": False}
        )
        jti = payload.get("jti")
        if jti:
            _token_blacklist.add(jti)
    except Exception:
        pass


security = HTTPBearer(auto_error=False)
async def get_current_user_token(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)
) -> str:
    """
    获取并验证 Access Token
    
    从 Authorization Header 中提取 Token
    格式：Bearer <access_token>
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未提供认证令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    token = credentials.credentials
    return token