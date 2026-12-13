from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from codeforces_search_engine.models import Contest, Problem, Tag, problem_tags
from datetime import datetime, timezone

BATCH_SIZE = 500


def _chunked(items: list, size: int):
    for i in range(0, len(items), size):
        yield items[i : i + size]


async def sync_contests(session: AsyncSession, raw_contests: list[dict]) -> int:
    rows_by_id = {}
    for contest in raw_contests:
        if "id" not in contest:
            continue
        ts = contest.get("startTimeSeconds")
        if ts is not None:
            start_time = datetime.fromtimestamp(ts, tz=timezone.utc)
        else:
            start_time = None
        rows_by_id[contest["id"]] = {
            "id": contest["id"],
            "name": contest.get("name"),
            "type": contest.get("type"),
            "phase": contest.get("phase"),
            "duration_seconds": contest.get("durationSeconds", 0),
            "start_time": start_time,
        }

    for chunk in _chunked(list(rows_by_id.values()), BATCH_SIZE):
        stmt = pg_insert(Contest).values(chunk)
        stmt = stmt.on_conflict_do_update(
            index_elements=["id"],
            set_={
                "name": stmt.excluded.name,
                "type": stmt.excluded.type,
                "phase": stmt.excluded.phase,
                "duration_seconds": stmt.excluded.duration_seconds,
                "start_time": stmt.excluded.start_time,
            },
        )
        await session.execute(stmt)
    await session.commit()
    return len(rows_by_id)


async def sync_problems(
    session: AsyncSession, raw_problems: list[dict], raw_stats: list[dict]
) -> int:
    stats_map = {}
    for stat in raw_stats:
        if "contestId" not in stat or "index" not in stat:
            continue
        stats_map[(stat["contestId"], stat["index"])] = stat.get("solvedCount", 0)
    problem_by_key = {}
    tags_by_key = {}

    for problem in raw_problems:
        cid = problem.get("contestId")
        idx = problem.get("index")
        if not cid or not idx or "name" not in problem:
            continue

        key = (cid, idx)
        problem_by_key[key] = {
            "contest_id": cid,
            "index": idx,
            "name": problem["name"],
            "rating": problem.get("rating"),
            "solved_count": stats_map.get(key, 0),
        }
        tags_by_key[key] = problem.get("tags", [])

    all_tags = {tag for tags in tags_by_key.values() for tag in tags}
    if all_tags:
        insert_tags = (
            pg_insert(Tag)
            .values([{"name": t} for t in all_tags])
            .on_conflict_do_nothing(index_elements=["name"])
        )
        await session.execute(insert_tags)

    result = await session.execute(select(Tag.name, Tag.id))
    tag_id_map = dict(result.all())

    for chunk in _chunked(list(problem_by_key.values()), BATCH_SIZE):
        stmt = pg_insert(Problem).values(chunk)
        stmt = stmt.on_conflict_do_update(
            constraint="uq_problem_contest_index",
            set_={
                "name": stmt.excluded.name,
                "rating": stmt.excluded.rating,
                "solved_count": stmt.excluded.solved_count,
            },
        )
        await session.execute(stmt)

    result = await session.execute(
        select(Problem.contest_id, Problem.index, Problem.id)
    )
    problem_id_map = {(cid, idx): pid for cid, idx, pid in result.all()}
    link_rows = []
    for key, tag_list in tags_by_key.items():
        pid = problem_id_map[key]
        for tag_name in set(tag_list):
            link_rows.append({"problem_id": pid, "tag_id": tag_id_map[tag_name]})
    for chunk in _chunked(link_rows, BATCH_SIZE):
        await session.execute(
            pg_insert(problem_tags)
            .values(chunk)
            .on_conflict_do_nothing(index_elements=["problem_id", "tag_id"])
        )
    await session.commit()
    return len(problem_by_key)
