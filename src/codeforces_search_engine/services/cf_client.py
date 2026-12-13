import httpx
from codeforces_search_engine.config import settings
import time
import asyncio


class CodeforcesAPIError(Exception):
    pass


TIMEOUT_SECONDS = 30.0
MIN_REQUEST_INTERVAL_SECONDS = 2.1


class CodeforcesClient:
    def __init__(self, client: httpx.AsyncClient | None = None):
        self._owns_client = client is None
        if client is not None:
            self.client = client
        else:
            self.client = httpx.AsyncClient(
                base_url=settings.CF_API_BASE_URL, timeout=TIMEOUT_SECONDS
            )
        self._last_request_time: float = 0.0

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self._owns_client:
            await self.client.aclose()

    async def _get(self, endpoint: str, params: dict | None = None):
        elapsed = time.monotonic() - self._last_request_time
        if elapsed < MIN_REQUEST_INTERVAL_SECONDS:
            time_remaining = MIN_REQUEST_INTERVAL_SECONDS - elapsed
            await asyncio.sleep(time_remaining)
        try:
            response = await self.client.get(endpoint, params=params)
        except httpx.HTTPError as exc:
            raise CodeforcesAPIError(f"Request failed: {exc}") from exc
        finally:
            self._last_request_time = time.monotonic()
        try:
            data = response.json()
        except ValueError as exc:
            try:
                response.raise_for_status()
            except httpx.HTTPError as http_exc:
                raise CodeforcesAPIError(f"Request failed: {http_exc}") from http_exc
            raise CodeforcesAPIError("Invalid JSON response from Codeforces") from exc
        if data.get("status") != "OK":
            raise CodeforcesAPIError(
                data.get("comment", "Unknown Codeforces API error")
            )

        try:
            response.raise_for_status()
        except httpx.HTTPError as exc:
            raise CodeforcesAPIError(f"Request failed: {exc}") from exc

        return data["result"]

    async def fetch_problems(self) -> tuple[list[dict], list[dict]]:
        result = await self._get("/problemset.problems")
        return (result["problems"], result["problemStatistics"])

    async def fetch_contests(self, gym: bool = False) -> list[dict]:
        result = await self._get("/contest.list", params={"gym": str(gym).lower()})
        return result
