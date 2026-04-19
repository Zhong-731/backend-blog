from fastapi import APIRouter, Depends, HTTPException, status
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession

from core.security import get_current_user_token
from db.session import get_db
from crud import user as  user_curd
from schemas.token import RefreshTokenRequest
from schemas.user import LoginRequest, RegisterRequest, UserUpdatePasswordRequest, UserRoleAssignRequest, UserUpateRequest
from core.security import   revoke_token, refresh_access_token
from core.exceptions import AuthenticationError, AccountDisabledError, UserAlreadyExistsError, UserNotFoundError


router = APIRouter(prefix="/user", tags=["用户管理"])


# ==================== 用户 - 路由接口 ====================
@router.post("/register", summary="用户注册", response_model=dict)
async def user_register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    用户注册
    - **mobile**: 手机号（11 位）
    - **password**: 密码（至少 6 位）
    - **username**: 用户名（可选）
    - **email**: 邮箱（可选）
    - **nickname**: 昵称（可选）
    - **avatar**: 头像（可选）
    """
    try:
        result = await user_curd.register(
            db=db,
            mobile=request.mobile,
            password=request.password,
            username=request.username,
            email=request.email,
            nickname=request.nickname,
            avatar=request.avatar
        )
        
        return {
            "code": 200,
            "message": "注册成功",
            "data": result
        }
    except UserAlreadyExistsError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"注册失败：{str(e)}"
        )


@router.post("/login", summary="用户登录", response_model=dict)
async def user_login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    用户登录
    
    - **mobile**: 手机号
    - **password**: 密码
    
    返回双 Token（Access Token + Refresh Token）
    """
    try:
        # 登录获取 Token
        token_data = await user_curd.login(db=db, mobile=request.mobile, password=request.password)
                
        return {
            "code": 200,
            "message": "登录成功",
            "data": token_data
        }
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except AccountDisabledError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"登录失败：{str(e)}"
        )

@router.post("/logout", summary="用户登出")
async def user_logout(
    token: str = Depends(get_current_user_token)
):
    """
    用户登出
    
    将当前 Access Token 加入黑名单，使其立即失效
    """
    try:
        revoke_token(token)
        
        return {
            "code": 200,
            "message": "登出成功",
            "data": ''
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"登出失败：{str(e)}"
        )
@router.get("/me", summary="获取当前用户信息", response_model=dict)
async def get_me(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
    """
    获取当前登录用户信息
    
    需要在 Header 中携带 Authorization: Bearer <access_token>
    """
    try:
        user_info = await user_curd.get_current_user(db=db, token=token)
        
        return {
            "code": 200,
            "message": "获取成功",
            "data": user_info
        }
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except UserNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except AccountDisabledError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户信息失败：{str(e)}"
        )


@router.put("/{user_id}", summary="更新用户", response_model=dict)
async def update_user(
    user_id: int,
    request: UserUpateRequest,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
    """
    更新用户

    - **user_id**: 用户ID (路径参数)

    - **username**: 用户名（必填）
    - **nickname**: 昵称（必填）
    - **email**: 邮箱（可选）
    - **avatar**: 头像（可选）

    需要在 Header 中携带 Authorization: Bearer <access_token>

    """
    try:
        await user_curd.update_user(
            db=db,
            token=token,
            user_id=user_id,
            username=request.username,
            nickname=request.nickname,
            email=request.email,
            avatar=request.avatar
        )
        return {
            "code": 200,
            "message": "更新用户成功",
            "data": None
        }
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except UserNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"更新用户失败: {str(e)}"
        )

@router.put("/update_password", summary="用户修改密码", response_model=dict)
async def update_password(
    request: UserUpdatePasswordRequest,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
): 
    """
    获取当前登录用户的密码
    
    需要在 Header 中携带 Authorization: Bearer <access_token>
    """
    try:
        data = await user_curd.update_password(
            db=db, 
            token=token, 
            old_password=request.old_password,
            new_password=request.new_password
            )

        return {
            "code": 200,
            "message": "修改用户密码成功",
            "data": data
        }
    except UserNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    
    except AccountDisabledError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"修改用户密码失败: {str(e)}"
        )

@router.get("/list", summary="获取用户列表（管理员）", response_model=dict)
async def list_users(
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token),
    page: int = 1,
    page_size: int = 10,
    is_active: Optional[bool] = True,
    keyword: Optional[str] = None,
    include_deleted: bool = False
):
    """
    获取用户列表（分页）
    
    - **page**: 页码（从 1 开始）
    - **page_size**: 每页数量
    - **is_active**: 账户状态筛选
    - **keyword**: 关键词搜索（手机号/用户名/昵称）
    - **include_deleted**: 是否包含已删除用户（默认 False）
    
    后续可能增加管理员权限
    """
    try:
        # TODO: 在此处添加管理员权限验证
        result = await user_curd.list_users(
            db=db,
            token=token,
            page=page,
            page_size=page_size,
            is_active=is_active,
            keyword=keyword,
            include_deleted=include_deleted
        )
        
        return {
            "code": 200,
            "message": "用户列表获取成功",
            "data": result
        }
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取用户列表失败：{str(e)}"
        )

@router.post("/token/refresh", summary="刷新 Access Token", response_model=dict)
async def refresh_token(
    request: RefreshTokenRequest,
):
    """
    使用 Refresh Token 刷新 Access Token
    
    - **refresh_token**: 刷新令牌
    
    注意：
    1. Refresh Token 是一次性的，使用后旧 Refresh Token 会失效。
    2. 返回新的 Access Token 和新的 Refresh Token。
    """
    try:
        # 调用 security 中的刷新逻辑
        token_pair = refresh_access_token(request.refresh_token)
        
        if token_pair is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh Token 无效、已过期或已被重用",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        return {
            "code": 200,
            "message": "刷新成功",
            "data": {
                "access_token": token_pair.access_token,
                "refresh_token": token_pair.refresh_token,
                "token_type": token_pair.token_type,
                "expires_in": token_pair.expires_in
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"刷新 Token 失败：{str(e)}"
        )


@router.get("/{user_id}", summary="用户详情", response_model=dict)
async def user_detail_api(
    user_id: int,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
    """
    根据id获取用户详情

    - **user_id**: 用户ID （路径参数）

    """
    try:
        user = await user_curd.get_user_by_id(
            db=db,
            token=token,
            user_id=user_id
        )

        return {
            "code": 200,
            "message": "获取用户详情成功",
            "data": user
        }
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    except UserNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取角色详情失败：{str(e)}"
        )


@router.put("/{user_id}/roles", summary="用户分配角色", response_model=dict)
async def assign_user_roles(
    user_id: int,
    request: UserRoleAssignRequest,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
    """
    为指定用户分配角色
    
    - **user_id**: 用户ID (路径参数)
    - **role_ids**: 角色 ID 列表 (请求体)
    
    ⚠️ 注意：此操作会覆盖用户原有的角色列表

    后续可能增加管理员权限
    """
    try:
        # 调用 CRUD 层分配角色
        await user_curd.assign_roles_to_user(
            db=db,
            token=token,
            user_id=user_id,
            role_ids=request.role_ids
        )
        
        return {
            "code": 200,
            "message": "角色分配成功",
            "data": 'null'
        }

    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    except UserNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"分配角色失败：{str(e)}"
        )