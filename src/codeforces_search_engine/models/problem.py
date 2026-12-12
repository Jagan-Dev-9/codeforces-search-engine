from sqlalchemy import Column, ForeignKey, Integer, String, Table, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from codeforces_search_engine.db import Base

problem_tags = Table(
    "problem_tags",
    Base.metadata,
    Column(
        "problem_id", ForeignKey("problems.id", ondelete="CASCADE"), primary_key=True
    ),
    Column("tag_id", ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True),
)


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(64), unique=True, index=True)


class Problem(Base):
    __tablename__ = "problems"
    __table_args__ = (
        UniqueConstraint("contest_id", "index", name="uq_problem_contest_index"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    contest_id: Mapped[int] = mapped_column(index=True)
    index: Mapped[str] = mapped_column(String(10))
    name: Mapped[str] = mapped_column(String(255))
    rating: Mapped[int | None] = mapped_column(nullable=True, index=True)
    solved_count: Mapped[int] = mapped_column(default=0, index=True)

    tags: Mapped[list[Tag]] = relationship(
        secondary=problem_tags,
        lazy="selectin",
    )
