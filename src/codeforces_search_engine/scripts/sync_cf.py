import asyncio
from codeforces_search_engine.services.cf_client import CodeforcesClient
from codeforces_search_engine.db import AsyncSessionLocal
from codeforces_search_engine.services.ingestor import sync_contests, sync_problems
import time


async def run_sync() -> None:
    start_time = time.perf_counter()
    async with CodeforcesClient() as cf:
        raw_contests = await cf.fetch_contests(gym=False)
        raw_problems, raw_stats = await cf.fetch_problems()
    async with AsyncSessionLocal() as session:
        contest_count = await sync_contests(session, raw_contests)
        problem_count = await sync_problems(session, raw_problems, raw_stats)
    elapsed = time.perf_counter() - start_time
    print(
        f"Synced {contest_count} contests and {problem_count} problems in {elapsed:.2f}s."
    )


if __name__ == "__main__":
    asyncio.run(run_sync())
