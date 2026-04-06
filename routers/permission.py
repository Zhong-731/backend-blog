from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from db.session import get_db
from core.security import get_current_user_token
from core.exceptions import AuthenticationError,PermissionAlreadyExistsError, PermissionNotFoundError, PermissionInUseError
from crud import permission as perm_curd
from schemas.user import PermissionCreateRequest, PermissionUpdateRequest

router = APIRouter(prefix='/permission', tags=['权限管理'])

# ==================== 权限 - 路由接口 ====================
@router.post("", summary="创建权限", response_model=dict)
async def create_permission(
    request: PermissionCreateRequest,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
    """
    创建权限

    """
    try:
        result = await perm_curd.add_permission(
            db=db,
            token=token,
            name=request.name,
            code=request.code,
            description=request.description,
            type=request.type,
            pid=request.pid,
            enVisible=request.enVisible
        )
        
        return {
            "code": 200,
            "message": "权限创建成功",
            "data": {
              "id": result.id,
              "name": result.name,
              "code": result.code,
              "description": result.description,
              "type": result.type,
              "pid": result.pid,
              "enVisible": result.enVisible,
            }
        }
    except AuthenticationError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e), headers={"WWW-Authenticate": "Bearer"},)
    except PermissionAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"创建失败: {str(e)}")

@router.put("/{perm_id}", summary="更新权限", response_model=dict)
async def update_permission(
    perm_id: int,
    request: PermissionUpdateRequest,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
    try:
        await perm_curd.update_permission(
            db=db, token=token, perm_id=perm_id, name=request.name,
            description=request.description, type=request.type,
            pid=request.pid, enVisible=request.enVisible
        )
        return {"code": 200, "message": "权限更新成功", "data": 'null'}
    except AuthenticationError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
    except PermissionNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except PermissionAlreadyExistsError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.delete("/{perm_id}", summary="删除权限", response_model=dict)
async def delete_permission(
    perm_id: int,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
    """
    删除权限
    - **perm_id**: 权限 ID
    """
    try:
        await perm_curd.del_permission(
            db=db,
            token=token,
            perm_id=perm_id
        )

        return {
            "code": 200,
            "message": "删除成功",
            "data": 'null'
        }
    except AuthenticationError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
    except PermissionNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"删除失败: {str(e)}")



@router.get("/list", summary="获取权限列表", response_model=dict)
async def get_permission_list(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token),
    page: int = 1,
    page_size: int = 100,
    type: Optional[int] = None,
    keyword: Optional[str] = None
):
    """
    分页获取权限列表
    - **page**: 页码(从1开始)
    - **page_size**: 每页数量
    - **type**: 权限类型（默认为空）  
    - **keyword**: 关键词搜索（默认为空）
    """
    try:
        result = await perm_curd.list_permissions(
            db=db,
            token=token,
            page=page,
            page_size=page_size,
            type=type,
            keyword=keyword
        )
        
        items = []
        for p in result["items"]:
            items.append({
                "id": p.id,
                "name": p.name,
                "code": p.code,
                "description": p.description,
                "type": p.type,
                "pid": p.pid,
                "enVisible": p.enVisible
            })
            
        return {
            "code": 200,
            "message": "获取成功",
            "data": {
                "total": result["total"],
                "page": result["page"],
                "page_size": result["page_size"],
                "items": items
            }
        }
    except AuthenticationError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
    except PermissionInUseError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"获取失败: {str(e)}")
    

@router.get('/{perm_id}', summary="获取权限详情", response_model=dict)
async def get_permission_detail(
    perm_id: int,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
    try:
        perm = await perm_curd.get_permission_by_id(
            db=db,
            token=token,
            perm_id=perm_id
        )

        return {
            "code": 200,
            "message": "获取成功",
            "data": {
                "id": perm.id,
                "name": perm.name,
                "code": perm.code,
                "description": perm.description,
                "type": perm.type,
                "pid": perm.pid,
                "enVisible": perm.enVisible,
            }
        }
    except AuthenticationError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))
    except PermissionNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"获取失败: {str(e)}")