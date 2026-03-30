"""
用户数据库模型
 -用户模型 
 -角色模型
 -权限模型

"""

from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime, timezone

Base = declarative_base()

class User(Base):
    """用户模型"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    mobile = Column(String(11), unique=True, nullable=False, index=True, comment="手机号")
    username = Column(String(50), nullable=False, comment="用户名")
    email = Column(String(100), unique=True, nullable=True, index=True, comment="邮箱")
    password_hash = Column(String(255), nullable=False, comment="密码哈希")
    is_active = Column(Boolean, default=True, comment="账户状态")
    is_admin = Column(Boolean, default=False, comment="是否管理员")
    avatar = Column(String(255), nullable=True, comment="头像 URL")
    nickname = Column(String(50), nullable=True, comment="昵称")
    role_ids = Column(JSON, default=list, comment="角色 ID 列表 [1, 2, 3]")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), comment="创建时间")
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), comment="更新时间")
    last_login = Column(DateTime, nullable=True, comment="最后登录时间")
    login_count = Column(Integer, default=0, comment="登录次数")
    
    def __repr__(self):
        return f"<User(id={self.id}, mobile={self.mobile})>"
    

class Role(Base):
    """角色模型"""
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), nullable=False, comment="角色名字")
    code = Column(String(50), unique=True, nullable=False, comment="角色代码")
    description = Column(Text, nullable=True, comment="角色描述")
    state = Column(Integer, default=1, comment="角色状态：1-启用，0-禁用")
    perm_ids = Column(JSON, default=list, comment="权限 ID 列表 [1, 2, 3]")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), comment="创建时间")
    
    def __repr__(self):
        return f"<Role(id={self.id}, name={self.name})>"