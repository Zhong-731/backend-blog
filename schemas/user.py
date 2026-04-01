"""
用户数据模型（Pydantic）
"""
from pydantic import BaseModel, Field, EmailStr
from typing import Optional, List
from schemas.token import TokenResponse

class LoginRequest(BaseModel):
    """登录请求"""
    mobile: str = Field(..., min_length=11, max_length=11, description="手机号")
    password: str = Field(..., min_length=6, description="密码")


class RegisterRequest(BaseModel):
    """注册请求"""
    mobile: str = Field(..., min_length=11, max_length=11, description="手机号")
    password: str = Field(..., min_length=6, description="密码")
    username: Optional[str] = Field(None, max_length=50, description="用户名")
    email: Optional[EmailStr] = Field(None, description="邮箱")
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")

class LoginResponse(BaseModel):
    """登录响应"""
    token: TokenResponse

class UserCreate(BaseModel):
    """用户创建请求"""
    mobile: str = Field(..., min_length=11, max_length=11, pattern=r'^1[3-9]\d{9}$', description="手机号")
    password: str = Field(..., min_length=6, description="密码")
    username: Optional[str] = Field(None, min_length=3, max_length=50, description="用户名")
    email: Optional[EmailStr] = Field(None, description="邮箱")
    nickname: Optional[str] = Field(None, min_length=2, max_length=50, description="昵称")
    role_ids: Optional[List[int]] = Field(default=[1], description="角色 ID 列表")


class UserUpdate(BaseModel):
    """用户更新请求"""
    username: Optional[str] = Field(None, min_length=3, max_length=50, description="用户名")
    email: Optional[EmailStr] = Field(None, description="邮箱")
    nickname: Optional[str] = Field(None, min_length=2, max_length=50, description="昵称")
    avatar: Optional[str] = Field(None, description="头像 URL")


class UserInfoResponse(BaseModel):
    """用户基本信息响应"""
    id: int
    mobile: str
    username: Optional[str]
    email: Optional[str]
    nickname: Optional[str]
    avatar: Optional[str]
    is_active: bool
    is_admin: bool
    role_ids: list
    last_login: Optional[str]
    created_at: Optional[str]
    updated_at: Optional[str]


class RoleResponse(BaseModel):
    """角色响应"""
    id: int
    name: str
    code: str
    description: Optional[str]
    state: int
    perm_ids: List[int] = []
    
    class Config:
        orm_mode = True