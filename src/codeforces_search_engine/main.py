from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from codeforces_search_engine.api.routes import router

STATIC_DIR = Path(__file__).resolve().parent / "static"

app = FastAPI(title="Codeforces Search Engine")
app.include_router(router)


@app.get("/", include_in_schema=False)
async def index():
    return FileResponse(STATIC_DIR / "index.html")