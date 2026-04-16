from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_, desc
from datetime import datetime, timezone
from typing import Optional, List, Dict

from core.security import verify_token
from core.exceptions import AuthenticationError, NotFoundError, PermissionDeniedError
from models.article import Article
from models.user import User


# ---------- 文章 CRUD ----------
async def create_article(
    db: AsyncSession,
    token: str,
    title: str,
    content: str,
    summary: Optional[str] = None,
    images: Optional[List[str]] = None,
    is_published: bool = False,
) -> Article:
  """
  创建新文章

  参数：
    db: 数据库会话
    token: 令牌
    title: 标题
    content: 内容
    summary: 摘要
    images: 图片列表
    is_published: 是否发布

  返回：
    创建后的 Article 对象

  异常：
    AuthenticationError: Token 无效或已过期
  """
  token_data = verify_token(token, token_type='access')
  if token_data is None:
    raise AuthenticationError("Token 无效或已过期")
  
  author_id = token_data.user_id

  new_article = Article(
    author_id=author_id,
    title=title,
    content=content,
    summary=summary,
    images=images or [],
    is_published=is_published,
    del_status=0
  )

  db.add(new_article)
  await db.commit()
  await db.refresh(new_article)

  return new_article

async def delete_article(
    db: AsyncSession,
    token: str,
    article_id: int
) -> int:
    """
    软删除文章

    参数：
      db: 数据库会话
      token: 令牌
      article_id: 文章 ID

    返回：
      article_id

    异常：
      AuthenticationError: Token 无效
      NotFoundError: 文章不存在
      PermissionDeniedError: 无权限删除

    问题：
      现在注册登录之后谁都可以删除文章，只要发送请求
    """
    # 验证 Token
    token_data = verify_token(token, token_type="access")
    if token_data is None:
        raise AuthenticationError('Token 无效或已过期')
    
    # current_user_id = token_data.user_id

    #查询文章
    res = await db.execute(
        select(Article).where(
            Article.id == article_id,
            Article.del_status == 0
        )
    )
    article = res.scalar_one_or_none()

    if not article:
        raise NotFoundError("文章不存在")

    # TODO 权限校验 (管理员可以删除文章，自己能删除自己的，别人不能删除自己的，自己不能删除别人的)


    # 执行软删除
    article.del_status = 1
    article.updated_at = datetime.now(timezone.utc)

    await db.commit()

    return article_id

async def update_article(
    db: AsyncSession,
    token: str,
    article_id: int,
    title: Optional[str] = None,
    content: Optional[str] = None,
    summary: Optional[str] = None,
    images: Optional[List[str]] = None,
    is_published: Optional[bool] = None,
) -> Article:
    """
    更新文章

    参数：
      db: 数据库会话
      token: 令牌
      article_id: 文章 ID
      ...其他可选字段...

    返回：
      更新后的 Article 对象

    异常：
      AuthenticationError: Token 无效
      NotFoundError: 文章不存在
      PermissionDeniedError: 无权限修改

    """
    token_data = verify_token(token, token_type="access")
    if token_data is None:
        raise AuthenticationError('Token 无效或已过期')
    
    current_user_id = token_data.user_id

    res = await db.execute(
        select(Article).where(
            Article.id == article_id,
            Article.del_status == 0
        )
    )
    article = res.scalar_one_or_none()

    if not article:
        raise NotFoundError("文章不存在")

    # 权限校验 ———— 只有作者可以修改，管理员不能修改，别人不能修改，自己也不能修改别人的
    if article.author_id != current_user_id:
        raise PermissionDeniedError("无权修改此文章")

    # 4. 更新字段 (只更新传入的非 None 值)
    if title is not None:
        article.title = title
    if content is not None:
        article.content = content
    if summary is not None:
        article.summary = summary
    if images is not None:
        article.images = images
    if is_published is not None:
        article.is_published = is_published

    article.updated_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(article)

    return article

async def list_articles(
    db: AsyncSession,
    token: str,
    page: int = 1,
    page_size: int = 10,
    is_published: Optional[bool] = None,
    keyword: Optional[str] = None,
    author_id: Optional[int] = None # 这个是为了获取自己的文章
) -> Dict:
    """
    获取文章列表（分页）

    参数：
    db: 数据库会话
    token: 令牌
    page: 页码
    page_size: 每页数量
    is_published: 筛选发布状态 (None-全部, True-已发布, False-草稿)
    keyword: 关键词搜索
    author_id: 筛选作者
    category_id: 筛选分类

    返回：
    { "total": int, "page": int, "page_size": int, "items": List[Article] }

    异常：
    AuthenticationError: Token 无效
    """

    token_data = verify_token(token, token_type="access")
    if token_data is None:
       raise AuthenticationError("Token 无效或已过期")
    
    query = select(Article, User.nickname).join(User, Article.author_id==User.id).where(Article.del_status == 0)


    # 筛选发布状态
    if is_published is not None:
        query = query.where(Article.is_published == is_published)
    
    # 筛选作者
    if author_id is not None:
        query = query.where(Article.author_id == author_id)

    # 关键词搜索
    if keyword:
        query = query.where(
          or_(
              Article.title.ilike(f"%{keyword}%"),
              Article.summary.ilike(f"%{keyword}%")
          )
      )
        
    count_subquery = query.with_only_columns(Article.id).order_by(None).subquery()
    count_query = select(func.count()).select_from(count_subquery)
    
    total_res = await db.execute(count_query)
    total = total_res.scalar() or 0

    offset = (page - 1) * page_size
    query = query.order_by(desc(Article.created_at)).offset(offset).limit(page_size)

    res = await db.execute(query)
    results = res.all()
    
    # 6. 格式化返回数据
    items = []
    for article, nickname in results: # 元组
        items.append({
            "article": article,
            "author_nickname": nickname
        })

    return {
       "total": total,
       "page": page,
       "page_size": page_size,
       "items": items
    }

async def get_article_by_id(
    db: AsyncSession,
    token: str,
    article_id: int
) -> Dict:
    """
    根据 ID 获取文章详情

    参数：
      db: 数据库会话
      token: 令牌
      article_id: 文章 ID

    返回：
      Article 对象

    异常：
      AuthenticationError: Token 无效
      NotFoundError: 文章不存在
    """
    # 1. 验证 Token
    token_data = verify_token(token, token_type="access")
    if token_data is None:
        raise AuthenticationError('Token 无效或已过期')

    # 2. 查询文章 (排除软删除)
    res = await db.execute(
        select(
            Article, 
            User.nickname.label("author_nickname"),
            User.avatar.label("author_avatar")
        ).join(
            User, Article.author_id == User.id
        ).where(
            Article.id == article_id,
            Article.del_status == 0
        )
    )
    #使用 first() 获取元组 (Article, nickname, avatar)
    row = res.first()

    if not row:
        raise NotFoundError("文章不存在")

    article, author_nickname, author_avatar = row


    return {
        "article": article,
        "author_nickname": author_nickname,
        "author_avatar": author_avatar
    }