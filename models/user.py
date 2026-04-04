"""
用户数据库模型
 -用户模型 
 -角色模型
 -权限模型

"""

from sqlalchemy import  Integer, String, DateTime, Boolean, Text, JSON, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column
from db.session import Base
from datetime import datetime, timezone
from typing import Optional, List


class User(Base):
    """用户模型"""
    __tablename__ = "users"

    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, comment="用户ID")
    
    # 基本信息
    mobile: Mapped[str] = mapped_column(String(20), unique=True, index=True, nullable=False, comment="手机号（登录账号）")
    username: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="用户名")
    email: Mapped[Optional[str]] = mapped_column(String(100), unique=True, nullable=True, comment="邮箱")
    nickname: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, comment="用户昵称")
    avatar: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="头像URL")
    
    # 密码
    password_hash: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, comment="密码哈希值")
    
    # 状态
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False, comment="账户是否激活：True-激活，False-禁用")
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, comment="是否管理员：True-是，False-否")
    del_status: Mapped[int] = mapped_column(SmallInteger, default=0, comment=("软删除状态：0-未删除，1-已删除"))


    # 登录信息
    last_login: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True, comment="最后登录时间（UTC）")
    login_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="累计登录次数")
    
    # 角色关联（假设使用 JSON 存储角色 ID 列表）
    role_ids: Mapped[Optional[List[int]]] = mapped_column(JSON, nullable=True, default=list)
    
    # 时间戳
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=lambda: datetime.now(timezone.utc), 
        nullable=False,
        comment="创建时间（UTC）"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="最后更新时间（UTC）"
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, mobile={self.mobile}, username={self.username})>"
    

class Role(Base):
    """角色模型"""
    __tablename__ = "roles"
    
    # 主键
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, comment="角色ID")
    
    # 基本信息
    name: Mapped[str] = mapped_column(String(50), nullable=False, comment="角色名字") # 非空越苏
    code: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="角色代码") # 唯一约束
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="角色描述")
    
    # 状态
    state: Mapped[int] = mapped_column(Integer, default=1, comment="角色状态：1-启用，0-禁用")
    del_status: Mapped[int] = mapped_column(SmallInteger, default=0, comment="角色是否删除：1-已删除，0-未删除")

    # 权限关联（使用 JSON 存储权限 ID 列表）
    perm_ids: Mapped[Optional[List[int]]] = mapped_column(JSON, nullable=True, default=list, comment="权限 ID 列表 [1, 2, 3]")
    
    # 时间戳
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=lambda: datetime.now(timezone.utc), 
        nullable=False,
        comment="创建时间"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="更新时间"
    )

    def __repr__(self) -> str:
        return f"<Role(id={self.id}, name={self.name})>"
    

class Permission(Base):
    """权限模型"""
    __tablename__ = "permissions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, comment="权限ID")

    # 基本信息
    name: Mapped[str] = mapped_column(String(50), nullable=False, comment="权限名称")
    code: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, comment="权限编码")
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True, comment="权限点描述")
    
    # 权限类型
    type: Mapped[SmallInteger] = mapped_column(SmallInteger, default=1, comment="权限点类型：1为页面路由权限点, 2为按钮权限点")
    
    # 父级关系
    pid: Mapped[Optional[SmallInteger]] = mapped_column(SmallInteger, nullable=True, comment="权限点父级id")

    # 状态
    enVisible: Mapped[int] = mapped_column(SmallInteger, default=1, comment="权限点开启状态：0关闭, 1开启")
    del_status: Mapped[int] = mapped_column(SmallInteger, default=0, comment="权限点是否删除：1-已删除，0-未删除")

    # 时间戳
    created_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=lambda: datetime.now(timezone.utc), 
        nullable=False,
        comment="创建时间"
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="更新时间"
    )

    def __repr__(self) -> str:
        return f"<Permission(id={self.id}, name={self.name}, code={self.code})>"