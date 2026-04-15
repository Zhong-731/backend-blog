from sqlalchemy import Integer, String, Text, Boolean, DateTime, SmallInteger, ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column
from typing import Optional, List
from datetime import datetime, timezone

from db.session import Base

class Article(Base):
  "文章模型"
  __tablename__ = "articles"

  id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, comment="文章ID") 

  # 基本信息
  title: Mapped[str] = mapped_column(String(200), nullable=False, comment="文章标题")
  content: Mapped[str] = mapped_column(Text, nullable=False, comment="文章内容")
  summary: Mapped[Optional[str]] = mapped_column(String(500), nullable=True, comment="文章摘要")
  images: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True, comment="文章配置URL列表")

  # 状态
  is_published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, comment="是否发布")
  
  # 软删除
  del_status: Mapped[int] = mapped_column(SmallInteger, default=0, comment="软删除状态：0-未删除，1-已删除")

  # 外键约束
  author_id: Mapped[int] = mapped_column(
    Integer,
    ForeignKey("users.id"), 
    nullable=False, 
    index=True,  # 添加索引，提升按作者查询的性能
    comment="作者ID"
  )

   # 时间戳
  created_at: Mapped[datetime] = mapped_column(
      DateTime, 
      default=lambda: datetime.now(timezone.utc), 
      nullable=False,
      comment="创建时间（UTC）"
  )
  updated_at: Mapped[datetime] = mapped_column(
      DateTime, 
      default=lambda: datetime.now(timezone.utc),
      onupdate=lambda: datetime.now(timezone.utc),
      nullable=False,
      comment="最后更新时间（UTC）"
  )

  def __repr__(self) -> str:
      return f"<Article(id={self.id}, title='{self.title}')>"