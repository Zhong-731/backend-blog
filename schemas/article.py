from pydantic import BaseModel, Field
from typing import Optional, List

class ArticleBase(BaseModel):
    "文章基础模型"
    title: str = Field(..., min_length=1, max_length=200, description="文章标题")
    content: str = Field(..., description="文章内容")
    summary: Optional[str] = Field(None, max_length=500, description="文章摘要")
    images: Optional[List[str]] = Field(default_factory=list, description="配图列表")
    is_published: bool = Field(False, description="是否发布")

class ArticleCreate(ArticleBase):
    "文章创建模型"
    pass

class ArticleUpdate(BaseModel):
    "文章更新模型"
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = None
    summary: Optional[str] = None
    images: Optional[List[str]] = None
    is_published: Optional[bool] = None



