from codeforces_search_engine.db import Base
from sqlalchemy import Column, ForeignKey, Text, String, Table, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from datetime import datetime
from sqlalchemy import DateTime
from codeforces_search_engine.models.problem import Tag

blog_tags = Table(
    "blog_tags",
    Base.metadata,
    Column(
        "blog_id", ForeignKey("blog_entries.id", ondelete="CASCADE"), primary_key=True
    ),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)

class BlogEntry(Base):
    __tablename__ = "blog_entries"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    title: Mapped[str] = mapped_column(String(500))
    author_handle: Mapped[str] = mapped_column(String(64),index=True)
    content_text: Mapped[str] = mapped_column(Text)
    rating: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )
    tags: Mapped[list[Tag]] = relationship(
        secondary=blog_tags,
        lazy="selectin"
    )