from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from codeforces_search_engine.db import Base
from datetime import datetime
from sqlalchemy import DateTime


class Contest(Base):
    __tablename__ = "contests"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    name: Mapped[str] = mapped_column(String(255))
    type: Mapped[str] = mapped_column(String(32))
    phase: Mapped[str] = mapped_column(String(32), index=True)
    duration_seconds: Mapped[int] = mapped_column(Integer)
    start_time: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
