from sqlalchemy.ext.asyncio import AsyncSession
import re
from sqlalchemy import and_, or_, select, func
from codeforces_search_engine.models import (
    Contest,
    Problem,
    SearchLog,
    Tag,
    problem_tags,
)
import math


async def search_problems(
    session: AsyncSession,
    q: str | None = None,
    tags: list[str] | None = None,
    tag_mode: str = "and",
    min_rating: int | None = None,
    max_rating: int | None = None,
    sort_by: str = "contest_id",
    order: str = "desc",
    page: int = 1,
    size: int = 20,
) -> dict:
    stmt = select(Problem)
    if q and q.strip():
        term = q.strip()
        match = re.fullmatch(r"(\d+)\s*([A-Za-z]\d*)", term)
        if match:
            cid, idx = match.groups()
            stmt = stmt.where(
                or_(
                    Problem.name.ilike(f"%{term}%"),
                    and_(Problem.contest_id == int(cid), Problem.index.ilike(idx)),
                )
            )
        else:
            stmt = stmt.where(Problem.name.ilike(f"%{term}%"))
    if min_rating is not None:
        stmt = stmt.where(Problem.rating >= min_rating)
    if max_rating is not None:
        stmt = stmt.where(Problem.rating <= max_rating)
    if tags:
        clean_tags = list({t.strip().lower() for t in tags if t.strip()})
        if clean_tags:
            subq = (
                select(problem_tags.c.problem_id)
                .join(Tag, Tag.id == problem_tags.c.tag_id)
                .where(Tag.name.in_(clean_tags))
            )
            if tag_mode == "and":
                subq = subq.group_by(problem_tags.c.problem_id).having(
                    func.count(func.distinct(Tag.name)) == len(clean_tags)
                )
            stmt = stmt.where(Problem.id.in_(subq))
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await session.execute(count_stmt)).scalar_one()
    total_pages = math.ceil(total / size) if total > 0 else 0
    sort_map = {
        "solved_count": Problem.solved_count,
        "rating": Problem.rating,
        "contest_id": Problem.contest_id,
    }
    sort_col = sort_map[sort_by]
    primary_order = (
        sort_col.asc().nulls_last() if order == "asc" else sort_col.desc().nulls_last()
    )
    stmt = stmt.order_by(primary_order, Problem.contest_id.desc(), Problem.index.asc())
    stmt = stmt.offset((page - 1) * size).limit(size)
    result = await session.execute(stmt)
    items = list(result.scalars().all())
    return {
        "items": items,
        "total": total,
        "page": page,
        "size": size,
        "total_pages": total_pages,
    }


async def search_contests(
    session: AsyncSession,
    q: str | None = None,
    contest_type: str | None = None,
    phase: str | None = None,
    page: int = 1,
    size: int = 20,
) -> dict:
    stmt = select(Contest)
    if q and q.strip():
        stmt = stmt.where(Contest.name.ilike(f"%{q.strip()}%"))
    if contest_type:
        stmt = stmt.where(Contest.type == contest_type)
    if phase:
        stmt = stmt.where(Contest.phase == phase)

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await session.execute(count_stmt)).scalar_one()
    total_pages = math.ceil(total / size) if total > 0 else 0

    stmt = (
        stmt.order_by(Contest.start_time.desc().nulls_last(), Contest.id.desc())
        .offset((page - 1) * size)
        .limit(size)
    )
    items = list((await session.execute(stmt)).scalars().all())
    return {
        "items": items,
        "total": total,
        "page": page,
        "size": size,
        "total_pages": total_pages,
    }


async def list_tags(session: AsyncSession) -> list[dict]:
    stmt = (
        select(
            Tag.id,
            Tag.name,
            func.count(problem_tags.c.problem_id).label("problem_count"),
        )
        .outerjoin(problem_tags, Tag.id == problem_tags.c.tag_id)
        .group_by(Tag.id, Tag.name)
        .order_by(func.count(problem_tags.c.problem_id).desc(), Tag.name.asc())
    )
    result = await session.execute(stmt)
    return [dict(row) for row in result.mappings().all()]


async def log_search(
    session: AsyncSession, query: str, section: str, result_count: int
) -> None:
    try:
        session.add(SearchLog(query=query, section=section, result_count=result_count))
        await session.commit()
    except Exception:
        await session.rollback()
