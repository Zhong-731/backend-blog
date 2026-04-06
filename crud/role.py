from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional, List

from core.exceptions import RoleAlreadyExistsError, AuthenticationError, RoleNotFoundError, RoleInUseError
from core.security import verify_token
from models.user import Role, User

# ---------- 角色 CRUD ----------
async def add_role(
    db: AsyncSession,
    token: str,
    name: str,
    code: str,
    description: Optional[str] = None,
    state: int = 1, # 默认启用
    perm_ids: Optional[List[int]] = None
) -> Role:
  """
    添加角色

    参数：
      db: 数据库会话
      token： 令牌
      name: 角色名称
      code: 角色代码（唯一标识）
      description: 角色描述 （选填）
      state: 角色状态 (1-启用， 0-禁用)
      perm_ids: 权限 ID 列表
    
    返回：
        创建的角色对象

    异常：
        AuthenticationError Token 无效或已过期
        RoleAlreadyExistsError: 角色代码已存在
  """
  token_data = verify_token(token, token_type="access")
  if token_data is None:
    raise AuthenticationError('Token 无效或已过期')

  res = await db.execute(
    select(Role).where(Role.code == code)
  )

  existing_role = res.scalar_one_or_none()
  
  if existing_role and existing_role.del_status == 0:
    raise RoleAlreadyExistsError()
  
  # 创建角色对象
  new_role = Role(
    name=name,
    code=code,
    description=description,
    state=state,
    perm_ids=perm_ids or []
  )

  db.add(new_role)
  await db.commit()
  await db.refresh(new_role)

  return new_role

async def del_role(
    db: AsyncSession,
    token: str,
    role_id: int
) -> int:
  """
    删除角色（软删除）

    参数：
      db: 数据库会话
      token: 令牌
      role_id: 角色id
    
    约束：
      如果有任何用户正在使用该角色，则禁止删除

    返回:
      role_id
    
    错误:
      AuthenticationError('Token 无效或已过期')
      RoleNotFoundError()
      RoleInUseError()
  """
  token_data = verify_token(token=token, token_type='access')
  if token_data is None:
    raise AuthenticationError('Token 无效或已过期')
  
  res = await db.execute(
    select(Role).where(Role.id == role_id)
  )

  existing_role = res.scalar_one_or_none()

  if existing_role is None or existing_role.del_status == 1:
    raise RoleNotFoundError()
  
  # 外键约束 - No Action
  users_res = await db.execute(
     select(User).where(User.del_status == 0)
  )

  for user in users_res.scalars().all():
     if user.role_ids and role_id in user.role_ids:
        raise RoleInUseError()

  # 软删除
  existing_role.del_status = 1
  await db.commit() 

  return role_id

async def update_role(
    db: AsyncSession,
    token: str,
    role_id: int,
    name: str,
    state: int,
    description: Optional[str],
    code: Optional[str] = ''
) -> Role:
  """
    更新角色

    参数：
      db: 数据库会话
      token: 令牌
      role_id: 角色id
      name: 角色名称
      code: 角色代码 ( 不可修改 已在路由里移除)
      description: 角色描述
      state: 角色状态

    return:
      更新后的角色对象
    
    error:
      AuthenticationError: Token 无效或已过期
      RoleNotFoundError: 角色不存在
      RoleAlreadyExistsError： 角色代码已存在
  """
  token_data = verify_token(token=token, token_type='access')
  if token_data is None:
    raise AuthenticationError('Token 无效或已过期')
  
  res1 = await db.execute(
    select(Role).where(Role.id == role_id)
  )
  existing_role1 = res1.scalar_one_or_none()

  if existing_role1 is None or existing_role1.del_status == 1:
    raise RoleNotFoundError()

  # 检查代码是否与其他未删除角色冲突 (不可修改 角色代码)
  if code != '':
    res2 = await db.execute(
      select(Role).where(
        Role.code == code and  Role.id != role_id
      )
    )
    existing_role2 = res2.scalar_one_or_none()

    if existing_role2 and existing_role2.del_status == 0:
      raise RoleAlreadyExistsError()
    

  existing_role1.name = name
  # existing_role1.code = code
  existing_role1.description = description
  existing_role1.state = state

  await db.commit()
  await db.refresh(existing_role1)

  return existing_role1
  
    
async def list_roles(
    db: AsyncSession,
    token: str,
    page: int = 1,
    page_size: int = 10,
    state: Optional[int] = None,
    keyword: Optional[str] = None
) -> dict:
  """
  获取角色列表（分页）

  参数：
    db: 数据库会话
    token: 令牌
    page: 页码（从 1 开始）
    page_size: 每页数量
    state: 角色状态筛选 (1-启用，0-禁用，None-全部)
    keyword: 关键词搜索（匹配名称或代码）
  
  返回：
    {
      "total": 总数,
      "page": 当前页码,
      "page_size": 每页数量,
      "items": 角色列表
    }
  
  异常：
    AuthenticationError: Token 无效或已过期
  """
  token_data = verify_token(token, token_type='access')
  if token_data is None:
    raise AuthenticationError('Token 无效或已过期')

  # 构建基础查询（只查询未删除的角色）
  query = select(Role).where(Role.del_status == 0)
  
  # 状态筛选
  if state is not None:
    query = query.where(Role.state == state)
  
  # 关键词搜索
  if keyword:
    from sqlalchemy import or_
    query = query.where(
      or_(
        Role.name.ilike(f"%{keyword}%"),
        Role.code.ilike(f"%{keyword}%")
      )
    )
  
  # 获取总数
  count_query = select(func.count()).select_from(query.subquery())
  total = await db.scalar(count_query)
  
  # 分页
  offset = (page - 1) * page_size
  query = query.offset(offset).limit(page_size).order_by(Role.id.desc())
  
  # 执行查询
  res = await db.execute(query)
  roles = list(res.scalars().all())
  
  return {
    "total": total,
    "page": page,
    "page_size": page_size,
    "items": roles
  }

async def get_role_by_id(
    db: AsyncSession,
    token: str,
    role_id: int
) -> Role:
    """
    根据 ID 获取角色详情

    参数：
      db: 数据库会话
      token: 令牌
      role_id: 角色 ID
    
    返回：
      角色对象
    
    异常：
      AuthenticationError: Token 无效或已过期
      RoleNotFoundError: 角色不存在或已删除
    """
    # 1. 验证 Token
    token_data = verify_token(token=token, token_type='access')
    if token_data is None:
        raise AuthenticationError('Token 无效或已过期')
    
    # 2. 查询角色
    res = await db.execute(
        select(Role).where(Role.id == role_id)
    )
    role = res.scalar_one_or_none()

    # 3. 检查是否存在且未删除
    if role is None or role.del_status == 1:
        raise RoleNotFoundError()
    
    return role

async def assign_permissions_to_role(
    db: AsyncSession,
    token: str,
    role_id: int,
    perm_ids: List[int]
) -> Role:
    """
    为角色分配权限

    参数：
      db: 数据库会话
      token: 令牌
      role_id: 角色 ID
      perm_ids: 权限 ID 列表
    
    返回：
      更新后的角色对象
    
    异常：
      AuthenticationError: Token 无效或已过期
      RoleNotFoundError: 角色不存在或已删除
    """
    # 1. 验证 Token
    token_data = verify_token(token=token, token_type='access')
    if token_data is None:
        raise AuthenticationError('Token 无效或已过期')
    
    # 2. 查询角色
    res = await db.execute(
        select(Role).where(Role.id == role_id)
    )
    role = res.scalar_one_or_none()

    # 3. 检查是否存在且未删除
    if role is None or role.del_status == 1:
        raise RoleNotFoundError()
    
    # 4. 更新权限列表
    # 注意：这里直接覆盖原有的 perm_ids。如果需要增量添加，请先获取原有列表合并
    role.perm_ids = perm_ids
    
    await db.commit()
    await db.refresh(role)
    
    return role