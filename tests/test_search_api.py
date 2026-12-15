from datetime import datetime, timezone
import pytest
from sqlalchemy import delete

from codeforces_search_engine.models import (
    Contest,
    Problem,
    SearchLog,
    Tag,
    problem_tags,
)


@pytest.fixture
async def seed_data(db_session):
    await db_session.execute(delete(problem_tags))
    await db_session.execute(delete(Problem))
    await db_session.execute(delete(Contest))
    await db_session.execute(delete(Tag))
    await db_session.execute(delete(SearchLog))

    c1 = Contest(
        id=2000,
        name="Codeforces Round 2000 (Div. 1)",
        type="CF",
        phase="FINISHED",
        duration_seconds=7200,
        start_time=datetime(2026, 1, 10, tzinfo=timezone.utc),
    )
    c2 = Contest(
        id=2001,
        name="Educational Codeforces Round 2001",
        type="ICPC",
        phase="BEFORE",
        duration_seconds=7200,
        start_time=datetime(2026, 2, 10, tzinfo=timezone.utc),
    )

    t_dp = Tag(name="dp")
    t_graphs = Tag(name="graphs")
    t_math = Tag(name="math")

    p1 = Problem(
        contest_id=2000,
        index="A",
        name="Alpha Tree",
        rating=1600,
        solved_count=5000,
        tags=[t_dp, t_graphs],
    )
    p2 = Problem(
        contest_id=2000,
        index="B",
        name="Beta Paths",
        rating=1900,
        solved_count=2000,
        tags=[t_dp],
    )
    p3 = Problem(
        contest_id=2001,
        index="A",
        name="Gamma Numbers",
        rating=None,
        solved_count=100,
        tags=[t_graphs, t_math],
    )

    db_session.add_all([c1, c2, p1, p2, p3])
    await db_session.commit()


async def test_tag_filtering_and_vs_or(client, seed_data):
    res_and = await client.get(
        "/api/problems",
        params={"tags": ["dp", "graphs"], "tag_mode": "and"},
    )
    assert res_and.status_code == 200
    body_and = res_and.json()
    assert body_and["total"] == 1
    assert body_and["items"][0]["name"] == "Alpha Tree"

    res_or = await client.get(
        "/api/problems",
        params={"tags": ["dp", "graphs"], "tag_mode": "or"},
    )
    assert res_or.status_code == 200
    assert res_or.json()["total"] == 3


async def test_problem_code_and_name_search(client, seed_data):
    res_code = await client.get("/api/problems", params={"q": "2000 A"})
    assert res_code.status_code == 200
    body = res_code.json()
    assert body["total"] == 1
    assert body["items"][0]["contest_id"] == 2000
    assert body["items"][0]["index"] == "A"
    assert body["items"][0]["url"] == "https://codeforces.com/problemset/problem/2000/A"

    res_name = await client.get("/api/problems", params={"q": "beta"})
    assert res_name.status_code == 200
    assert res_name.json()["total"] == 1


async def test_rating_bounds_exclude_unrated(client, seed_data):
    res = await client.get(
        "/api/problems",
        params={"min_rating": 1500, "max_rating": 2000},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 2
    assert all(item["rating"] is not None for item in body["items"])


async def test_pagination_and_validation_bounds(client, seed_data):
    res = await client.get("/api/problems", params={"page": 2, "size": 2})
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == 3
    assert body["total_pages"] == 2
    assert len(body["items"]) == 1

    bad = await client.get("/api/problems", params={"page": 0})
    assert bad.status_code == 422


async def test_contests_and_tags_endpoints(client, seed_data):
    res_contests = await client.get(
        "/api/contests",
        params={"type": "ICPC", "phase": "BEFORE"},
    )
    assert res_contests.status_code == 200
    c_body = res_contests.json()
    assert c_body["total"] == 1
    assert c_body["items"][0]["id"] == 2001

    res_tags = await client.get("/api/tags")
    assert res_tags.status_code == 200
    tags = res_tags.json()
    counts = {t["name"]: t["problem_count"] for t in tags}
    assert counts == {"dp": 2, "graphs": 2, "math": 1}
