"""
Token 数据模型（Pydantic）
"""

from datetime import datetime
from pydantic import BaseModel


class TokenData(BaseModel):
    """Token 数据模型"""
    user_id: int
    mobile: str
    token_type: str
    jti: str
    exp: datetime


class TokenPair(BaseModel):
    """Token 对模型"""
    access_token: str
    refresh_token: str
    token_type: str = "Bearer"
    expires_in: int

class TokenResponse(TokenPair):
    """Token 响应"""

class RefreshTokenRequest(BaseModel):
    """刷新 Token 请求"""
    refresh_token: str    