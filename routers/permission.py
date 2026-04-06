from fastapi import APIRouter, status, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_db
from core.security import get_current_user_token
from core.exceptions import AuthenticationError,PermissionAlreadyExistsError, PermissionNotFoundError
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