from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from typing import Optional, List, Dict

from core.exceptions import AuthenticationError, PermissionAlreadyExistsError, PermissionNotFoundError # 复用现有异常，或新建 PermissionNotFoundError
from core.security import verify_token
from models.user import Permission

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