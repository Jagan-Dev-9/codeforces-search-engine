from fastapi import APIRouter, Depends, Query
from codeforces_search_engine.schemas.search import (
    PaginatedProblems,
    PaginatedContests,
    TagOut,
)
from codeforces_search_engine.db import get_db
from codeforces_search_engine.services.search import (
    search_contests,
    search_problems,
    list_tags,
    log_search,
)
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Literal

router = APIRouter(prefix="/api", tags=["search"])


@router.get("/problems", response_model=PaginatedProblems)
async def get_problems(
    q: str | None = None,
    tags: list[str] | None = Query(default=None),
    tag_mode: Literal["and", "or"] = "and",
    min_rating: int | None = None,
    max_rating: int | None = None,
    sort_by: Literal["solved_count", "rating", "contest_id"] = "contest_id",
    order: Literal["asc", "desc"] = "desc",
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(get_db),
):
    data = await search_problems(
        session=session,
        q=q,
        tags=tags,
        tag_mode=tag_mode,
        min_rating=min_rating,
        max_rating=max_rating,
        sort_by=sort_by,
        order=order,
        page=page,
        size=size,
    )
    if q and q.strip():
        await log_search(session, q.strip(), "problems", data["total"])
    return data


@router.get("/contests", response_model=PaginatedContests)
async def get_contests(
    q: str | None = None,
    type: str | None = None,
    phase: str | None = None,
    page: int = Query(default=1, ge=1),
    session: AsyncSession = Depends(get_db),
    size: int = Query(default=20, ge=1, le=100),
):
    data = await search_contests(
        session=session,
        q=q,
        contest_type=type,
        phase=phase,
        page=page,
        size=size,
    )
    if q and q.strip():
        await log_search(session, q.strip(), "contests", data["total"])
    return data


@router.get("/tags",response_model=list[TagOut])
async def get_tags(
    session: AsyncSession = Depends(get_db)
):
    return await list_tags(session)