from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List

from db.session import get_db
from core.security import get_current_user_token
from core.exceptions import AuthenticationError, NotFoundError, PermissionDeniedError
from crud import article as article_crud
from schemas.article import ArticleCreate, ArticleUpdate

router = APIRouter(prefix="/articles", tags=["文章管理"])
# ==================== 文章 - 路由接口 ====================
@router.post("/", response_model=dict, summary="创建文章")
async def create_article_api(
    article_in: ArticleCreate,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
    """
    创建一篇新文章
    - 需要登录
    - 自动关联当前登录用户为作者
    """
    try:
        await article_crud.create_article(
            db=db,
            token=token,
            title=article_in.title,
            content=article_in.content,
            summary=article_in.summary,
            images=article_in.images,
            is_published=article_in.is_published,
        )
        return {
            "code": 200,
            "message": "文章创建成功",
            "data": "null"
        }
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))

    except Exception as e:
      raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail=f"文章创建失败：{str(e)}"
    )

@router.delete("/{article_id}", response_model=dict, summary="删除文章")
async def delete_article_api(
    article_id: int,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
    """
    软删除文章
    - 仅限作者本人删除
    """
    try:
        await article_crud.delete_article(
            db=db,
            token=token,
            article_id=article_id
        )

        return {
            "code": 200,
            "message": "文章删除成功",
            "data": None
        }
    
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionDeniedError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"文章删除失败：{str(e)}"
        )

@router.put("/{article_id}", response_model=dict, summary="更新文章")
async def update_article_api(
    article_id: int,
    article_in: ArticleUpdate,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
    """
    更新文章
    - 需要登录
    - 仅限作者本人修改
    """
    try:
        await article_crud.update_article(
            db=db,
            token=token,
            article_id=article_id,
            title=article_in.title,
            content=article_in.content,
            summary=article_in.summary,
            images=article_in.images,
            is_published=article_in.is_published
        )

        return {
            "code": 200,
            "message": "更新文章成功",
            "data": None
        }   

    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except PermissionDeniedError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"文章删除失败：{str(e)}"
        )


@router.get("/", response_model=dict, summary="分页获取文章列表")
async def list_article_api(
    page: int = Query(1, ge=1, description="页码，从1开始"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量，最大100"),
    is_published: Optional[bool] = Query(None, description="筛选发布状态：True-已发布, False-草稿, None-全部"),
    keyword: Optional[str] = Query(None, description="搜索关键词（标题或者内容）"),
    author_id: Optional[int] = Query(None, description="筛选特定作者的文章ID"),
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
    """
    分页获取文章列表
    - 需要登录
    - 支持按发布状态、关键词、作者筛选
    """
    try:
        result = await article_crud.list_articles(
            db=db,
            token=token,
            page=page,
            page_size=page_size,
            is_published=is_published,
            keyword=keyword,
            author_id=author_id
        )

        # 格式化返回数据，将ORM对象转换为字典
        items_data = []
        for item in result["items"]:
            article = item["article"]
            author_nickname = item["author_nickname"] # 获取连表查出的昵称
            items_data.append({
                "id": article.id,
                "title": article.title,
                "summary": article.summary,
                "images": article.images,
                "is_published": article.is_published,
                "author_id": article.author_id,
                "author_nickname": author_nickname,
                "create_at": article.created_at.isoformat() if article.created_at else None
            })
        
        return {
            "code": 200,
            "message": "获取文章列表成功",
            "data": {
                "total": result["total"],
                "page": result["page"],
                "page_size": result["page_size"],
                "items": items_data
            }
        }
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取文章列表失败：{str(e)}"
        )
    
@router.get('/{article_id}', response_model=dict, summary="获取文章详情")
async def get_article_detail_api(
    article_id: int,
    db: AsyncSession = Depends(get_db),
    token: str = Depends(get_current_user_token)
):
    """
    根据 ID 获取文章详情
    """
    try:
        result = await article_crud.get_article_by_id(
            db=db,
            token=token,
            article_id=article_id
        )

        article = result["article"]
        author_nickname = result["author_nickname"]
        author_avatar = result["author_avatar"]

        return {
            "code": 200,
            "message": "获取文章详情成功",
            "data": {
                "id": article.id,
                "title": article.title,
                "content": article.content,
                "summary": article.summary,
                "images": article.images,
                "is_published": article.is_published,
                "author_id": article.author_id,
                "author_nickname": author_nickname,
                "author_avatar": author_avatar, 
                "created_at": article.created_at.isoformat() if article.created_at else None,
                "updated_at": article.updated_at.isoformat() if article.updated_at else None
            }
        }
    except NotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except AuthenticationError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"获取文章详情失败：{str(e)}"
        )
    