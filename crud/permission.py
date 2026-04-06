from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from typing import Optional

from core.exceptions import AuthenticationError, PermissionAlreadyExistsError, PermissionNotFoundError, PermissionInUseError
from core.security import verify_token
from models.user import Permission, Role

async def add_permission(
    db: AsyncSession,
    token: str,
    name: str,
    code: str,
    description: Optional[str] = None,
    type: int = 1, # 默认一级权限
    pid: Optional[int] = 0, # 0 就是没有父级权限
    enVisible: int = 1 # 默认启用
) -> Permission:
  """
    添加权限

    约束：
    1. code 全局唯一（未删除记录中）
    2. name 在同级pid下唯一 （未删除记录中）
  """
  token_data = verify_token(token, token_type='access')
  if token_data is None:
    raise AuthenticationError('Token 无效或已过期')
  
  code_res = await db.execute(
    select(Permission).where(
      (Permission.code == code) & (Permission.del_status != 1)
    )
  )

  if code_res.scalar_one_or_none():
    raise PermissionAlreadyExistsError()
  
  name_query = select(Permission).where(
    (Permission.name == name) &
    (Permission.del_status == 0)
  )

  # pid是0或None 都被视为根节点层架 （没有父级）
  if pid is None or pid == 0:
    name_query = name_query.where(
      or_(Permission.pid.is_(None), Permission.pid == 0)
    )
  else:
    name_query = name_query.where(Permission.pid == pid)

  name_res = await db.execute(name_query)

  if name_res.scalar_one_or_none():
    raise PermissionAlreadyExistsError(f'同级目录下已存在名为{name}的权限')

  new_perm = Permission(
    name=name,
    code=code,
    description=description,
    type=type,
    pid=pid,
    enVisible=enVisible,
    del_status=0
  )

  db.add(new_perm)
  await db.commit()
  await db.refresh(new_perm)

  return new_perm

async def del_permission(
    db:AsyncSession,
    token: str,
    perm_id: int 
) -> bool:
    """
    删除权限（软删除）
    约束：如果有任何角色正在使用该权限，则禁止删除
    """
    token_data = verify_token(token=token, token_type='access')
    if token_data is None:
        raise AuthenticationError('Token 无效或已过期')
    
    res = await db.execute(
       select(Permission).where(
          (Permission.id == perm_id) & (Permission.del_status == 0))
    )

    existing_perm = res.scalar_one_or_none()

    if existing_perm is None:
       raise PermissionNotFoundError()

    # 【核心逻辑】 No Action
    roles_res = await db.execute(
       select(Role).where(Role.del_status == 0)
    )

    for role in roles_res.scalars().all():
       if role.perm_ids and perm_id in role.perm_ids:
          raise PermissionInUseError()

    # 软删除
    existing_perm.del_status = 1

    await db.commit()

    return True


async def update_permission(
    db: AsyncSession,
    token: str,
    perm_id: int,
    name: str,
    description: Optional[str],
    type: int,
    pid: int,
    enVisible: int
) -> Permission:
    """
    更新权限信息
    
    约束：
    1. 权限必须存在且未删除
    2. 修改后的 name 在同级 pid 下必须唯一（排除自身）
    """
    token_data = verify_token(token=token, token_type='access')
    if token_data is None:
        raise AuthenticationError('Token 无效或已过期')

    res = await db.execute(
        select(Permission).where(
            (Permission.id == perm_id) & (Permission.del_status == 0)
        )
    )
    perm = res.scalar_one_or_none()

    if not perm:
        raise PermissionNotFoundError()

    # 校验同级名称唯一性 (排除自身 ID)
    # 如果名称没变，理论上可以跳过，但为了保险起见通常还是查一下
    name_query = select(Permission).where(
        (Permission.name == name) &
        (Permission.del_status == 0) &
        (Permission.id != perm_id)  # 关键：排除自己
    )

    # 处理 pid 为 None 或 0 的情况
    target_pid = pid if pid != 0 else None
    
    if target_pid is None:
        name_query = name_query.where(
            or_(Permission.pid.is_(None), Permission.pid == 0)
        )
    else:
        name_query = name_query.where(Permission.pid == target_pid)

    name_res = await db.execute(name_query)
    if name_res.scalar_one_or_none():
        raise PermissionAlreadyExistsError(f'同级目录下已存在名为 "{name}" 的权限')

    # 4. 更新字段
    perm.name = name
    perm.description = description  # 存储时统一规范，0 存为 NULL 或者保持 0 视你的模型默认值而定，这里跟随输入
    perm.enVisible = enVisible

    # 5. 提交事务
    await db.commit()
    await db.refresh(perm)

    return perm

async def list_permissions(
    db: AsyncSession,
    token: str,
    page: int = 1,
    page_size: int = 100,
    type: Optional[int] = None,
    keyword: Optional[str] = None
) -> dict:
    """
    获取权限列表
    """
    token_data = verify_token(token, token_type='access')
    if token_data is None:
        raise AuthenticationError('Token 无效或已过期')

    # 基础查询
    query = select(Permission).where(Permission.del_status == 0)
    
    # 筛选
    if type is not None:
        query = query.where(Permission.type == type)
    
    if keyword:
        query = query.where(
            or_(
                Permission.name.ilike(f"%{keyword}%"),
                Permission.code.ilike(f"%{keyword}%")
            )
        )
    
    # 总数
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)
    
    # 分页 & 排序 (按 ID 升序通常有助于保持录入顺序，或者按 pid, id 排序)
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size).order_by(Permission.id.asc())
    
    res = await db.execute(query)
    perms = list(res.scalars().all())
    
    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": perms
    }

async def get_permission_by_id(
    db: AsyncSession,
    token: str,
    perm_id: int
) -> Permission:
    """
    获取权限详情
    """
    token_data = verify_token(token=token, token_type='access')
    if token_data is None:
        raise AuthenticationError('Token 无效或已过期')
    
    res = await db.execute(select(Permission).where(Permission.id == perm_id))
    perm = res.scalar_one_or_none()

    if perm is None or perm.del_status == 1:
        raise PermissionNotFoundError()
    
    return perm