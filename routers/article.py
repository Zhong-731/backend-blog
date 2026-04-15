from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List

from db.session import get_db
from core.security import get_current_user_token
from core.exceptions import AuthenticationError
from crud import article as article_crud
from schemas.article import ArticleCreate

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
