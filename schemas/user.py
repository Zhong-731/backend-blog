"""
用户数据模型（Pydantic）
"""
from pydantic import BaseModel, Field, EmailStr
from datetime import datetime
from typing import Optional, List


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


class UserResponse(BaseModel):
    """用户响应"""
    id: int
    mobile: str
    username: str
    email: Optional[str]
    nickname: Optional[str]
    avatar: Optional[str]
    is_active: bool
    is_admin: bool
    role_ids: List[int] = []
    created_at: datetime
    updated_at: datetime
    last_login: Optional[datetime]
    login_count: int
    
    class Config:
        orm_mode = True


class LoginResponse(BaseModel):
    """登录响应"""
    code: int = 200
    message: str = "登录成功"
    data: Optional[dict] = None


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