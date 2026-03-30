"""
密码安全模块
使用 bcrybt 进行密码哈希和验证
"""
from passlib.context import CryptContext
from typing import Optional
import hashlib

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