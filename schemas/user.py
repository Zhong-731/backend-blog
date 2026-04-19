"""
用户数据模型（Pydantic）
"""
from pydantic import BaseModel, Field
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
    email: Optional[str] = Field(None, description="邮箱")
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    avatar: Optional[str] = Field(None, max_length=255, description="头像URL")

class LoginResponse(BaseModel):
    """登录响应"""
    token: TokenResponse

class UserCreate(BaseModel):
    """用户创建请求"""
    mobile: str = Field(..., min_length=11, max_length=11, pattern=r'^1[3-9]\d{9}$', description="手机号")
    password: str = Field(..., min_length=6, description="密码")
    username: Optional[str] = Field(None, min_length=3, max_length=50, description="用户名")
    email: Optional[str] = Field(None, description="邮箱")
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

class UserUpateRequest(BaseModel):
    "用户更新请求"
    username: str = Field(..., min_length=1, max_length=50, description="用户名")
    nickname: str = Field(..., min_length=1, max_length=50, description="用户昵称")
    email: Optional[str] = Field(None, description="邮箱")
    avatar: Optional[str] = Field(None, description='头像URL')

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

class PermissionCreateRequest(BaseModel):
    "权限创建请求"
    name: str = Field(..., min_length=1, max_length=50, description="权限名称")
    code: str = Field(..., min_length=1, max_length=99, description="权限代码")
    description: str = Field(..., max_length=500, description="权限描述")
    type: int = Field(1, ge=1, le=2, description="权限类型：1-菜单/页面路由, 2-按钮/操作权限")
    pid: Optional[int] = Field(0, description="父级权限ID，0或null表示根节点")
    enVisible: int = Field(1, ge=0, le=1, description="权限状态：1-启用, 0-禁用")


class PermissionUpdateRequest(BaseModel):
    "权限更新请求"
    name: str = Field(..., min_length=1, max_length=50, description="权限名称")
    # 注意：通常不建议更新 code，因为它是前端鉴权的关键标识。如果必须更新，需确保全局唯一。
    # 如果业务不允许改 code，可以去掉这个字段，或者在 CRUD 层忽略它。
    code: str = Field(..., min_length=1, max_length=50, description="权限代码")
    description: Optional[str] = Field(None, max_length=500, description="权限描述")
    type: int = Field(..., ge=1, le=2, description="权限类型：1-菜单/页面路由, 2-按钮/操作权限")
    pid: int = Field(0, description="父级权限ID，0或null表示根节点")
    enVisible: int = Field(..., ge=0, le=1, description="是否可见：1-可见, 0-隐藏")

