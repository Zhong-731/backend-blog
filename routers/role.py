from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from core.security import get_current_user_token
from core.exceptions import AuthenticationError, RoleNotFoundError, RoleAlreadyExistsError
from db.session import get_db
from crud import role as role_curd
from schemas.user import RoleCreateRequest, RoleUpdateRequest


router = APIRouter(prefix="/role", tags=["角色管理"])


# ==================== 路由接口 ====================
@router.post("", summary="创建角色", response_model=dict)
async def create_role(
  request: RoleCreateRequest,
  db: AsyncSession = Depends(get_db),
  token: str = Depends(get_current_user_token)
):
  """
    创建新角色
    
    - **name**: 角色名称
    - **code**: 角色代码（唯一标识）
    - **description**: 角色描述（可选）
    - **state**: 角色状态 (1-启用，0-禁用)
    - **perm_ids**: 权限 ID 列表（可选）
    
    ⚠️ 后续可能增加管理员权限
    """
  try:
    result = await role_curd.add_role(
        db=db,
        token=token,
        name=request.name,
        code=request.code,
        description=request.description,
        state=request.state,
        perm_ids=request.perm_ids
      )
    return {
        "code": 200,
        "message": "角色创建成功",
        "data": {
            "id": result.id,
            "name": result.name,
            "code": result.code,
            "description": result.description,
            "state": result.state,
            "perm_ids": result.perm_ids or [],
            "created_at": result.created_at.isoformat() if result.created_at else None
        }
    }
  except AuthenticationError as e:
    raise HTTPException(
      status_code=status.HTTP_401_UNAUTHORIZED,
      detail=str(e),
      headers={"WWW-Authenticate": "Bearer"}
    )
  
  except RoleAlreadyExistsError as e:
    raise HTTPException(
      status_code=status.HTTP_400_BAD_REQUEST,
      detail=str(e),
    )
  
  except Exception as e:
      raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=f"创建角色失败：{str(e)}"
    )

@router.delete('/{role_id}', summary="删除角色", response_model=dict)
async def delete_role(
    role_id: int,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
  """
    删除指定角色
    
    - **role_id**: 角色ID
    
    ⚠️ 后续可能增加管理员权限校验
  """
  try:
    await role_curd.del_role(db=db, token=token, role_id=role_id)
    return {
        "code": 200,
        "message": "角色删除成功",
        "data": 'null'
    }

  except AuthenticationError as e:
    raise HTTPException(
      status_code=status.HTTP_401_UNAUTHORIZED,
      detail=str(e),
      headers={"WWW-Authenticate": "Bearer"}
    )
  
  except RoleNotFoundError as e:
    raise HTTPException(
      status_code=status.HTTP_404_NOT_FOUND,
      detail=str(e),
    )
  
  except Exception as e:
      raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=f"删除角色失败：{str(e)}"
    )
  
@router.put('/{role_id}', summary="修改角色", response_model=dict)
async def update_role(
    role_id: int,
    request: RoleUpdateRequest, 
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
  """
    修改指定角色信息
    
    - **role_id**: 角色ID (路径参数)
    - **name**: 角色名称 （不能为空）
    - **description**: 角色描述 (可为空)
    - **state**: 角色状态
    """
  
  try: 
    await role_curd.update_role(
      db=db,
      token=token,
      role_id=role_id,
      name=request.name,
      description=request.description,
      state=request.state
    )

    return {
            "code": 200,
            "message": "角色修改成功",
            "data": 'null'
        }
  
  except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )
  
  except RoleNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
  
  except RoleAlreadyExistsError as e:
        # 如果修改后的 code 与其他角色冲突
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    
  except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"修改角色失败：{str(e)}"
        )