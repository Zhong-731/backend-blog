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

class UserUpdatePasswordRequest(BaseModel):
    "用户修改密码请求"
    old_password: str = Field(..., min_length=6, description='旧密码')
    new_password: str = Field(..., min_length=6, description='新密码')

class UserRoleAssignRequest(BaseModel):
    """用户分配角色请求"""
    role_ids: List[int]

class RoleCreateRequest(BaseModel):
    """创建角色请求"""
    name: str = Field(..., min_length=1, max_length=50, description="角色名称")
    code: str = Field(..., min_length=1, max_length=50, description="角色代码（唯一标识）")
    description: Optional[str] = Field(None, max_length=500, description="角色描述")
    state: int = Field(1, ge=0, le=1, description="角色状态：1-启用，0-禁用")
    perm_ids: Optional[List[int]] = Field(default=None, description="权限 ID 列表")


class RoleUpdateRequest(BaseModel):
    """更新角色请求"""
    name: str = Field(..., min_length=1, max_length=50, description="角色名称")
    description: str = Field(..., max_length=500, description="角色描述")
    state: int = Field(..., ge=0, le=1, description="角色状态：1-启用，0-禁用")

class RolePermissionAssignRequest(BaseModel):
    """角色分配权限请求"""
    perm_ids: List[int]

class RoleResponse(BaseModel):
    """角色响应"""
    id: int
    name: str
    code: str
    description: Optional[str]
    state: int
    perm_ids: Optional[List[int]]
    created_at: Optional[str]
    updated_at: Optional[str]