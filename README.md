# Codeforces Search Engine

Fast search and filtering for Codeforces problems and contests, backed by PostgreSQL and an async FastAPI backend.

## What it does

- **Syncs Codeforces data:** Pulls problems, contests, and tags from the official Codeforces API and upserts them into PostgreSQL.
- **Problem & code search:** Search by problem title or jump straight to a problem code (`2000A`, `2000 A`, `2284C2`).
- **Tag filtering (`AND` / `OR`):** Filter across multiple tags—either matching every selected tag (relational division via `GROUP BY` + `HAVING`) or any of them.
- **Sorting & pagination:** Sort by contest, rating, or solve count (`NULLS LAST`) with deterministic tie-breakers (`contest_id DESC, index ASC`).
- **Query logging:** Logs search queries, sections, and result counts to PostgreSQL.
- **Integration tests:** Async test suite using `pytest`, `httpx.AsyncClient`, and transactional `SAVEPOINT` rollbacks so tests leave the main dataset untouched.

## Stack

- **API:** Python 3.12, FastAPI, Uvicorn, Pydantic v2
- **Database:** PostgreSQL, async SQLAlchemy 2.0, `asyncpg`, Alembic
- **HTTP & Testing:** `httpx`, `pytest`, `pytest-asyncio`, `uv`

## Layout

```text
src/codeforces_search_engine/
├── api/
│   └── routes.py          # /api/problems, /api/contests, /api/tags
├── models/                # SQLAlchemy ORM models (Problem, Contest, Tag, SearchLog)
├── schemas/
│   └── search.py          # Pydantic response models
├── scripts/               # CLI ingestion script
├── services/
│   ├── ingestor.py        # Codeforces API fetch & upsert logic
│   └── search.py          # Query builders, tag filtering, pagination
├── static/
│   └── index.html         # Search UI
├── config.py              # Settings / env loading
├── db.py                  # Async engine & session dependency
└── main.py                # FastAPI app & root route
tests/
├── conftest.py            # Async client & rollback fixtures
└── test_search_api.py     # API & search integration tests
```

## Local Setup

1. **Install dependencies**
   ```bash
   uv sync
   ```

2. **Set up `.env`**
   ```env
   DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/codeforces_search
   ```

3. **Run migrations**
   ```bash
   uv run alembic upgrade head
   ```

4. **Ingest data from Codeforces**
   ```bash
   uv run python -m codeforces_search_engine.scripts.<your_script_name>
   ```

5. **Run the server**
   ```bash
   uv run uvicorn codeforces_search_engine.main:app --reload
   ```
   - Search UI: `http://127.0.0.1:8000`
   - API docs: `http://127.0.0.1:8000/docs`

## Endpoints

| Method | Path | Description |
| :--- | :--- | :--- |
| `GET` | `/api/problems` | Search and filter problems (`q`, `tags`, `tag_mode`, `min_rating`, `max_rating`, `sort_by`, `order`, `page`, `size`) |
| `GET` | `/api/contests` | Search and filter contests (`q`, `type`, `phase`, `page`, `size`) |
| `GET` | `/api/tags` | All tags sorted by problem count |

## Tests

```bash
uv run pytest -v
```