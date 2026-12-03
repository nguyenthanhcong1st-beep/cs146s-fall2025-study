import logging
import sqlite3
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .db import init_db
from .routers import action_items, notes

FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    # Initialize storage at startup, so importing the app has no database side effects.
    load_dotenv()
    init_db()
    yield


app = FastAPI(title="Action Item Extractor", lifespan=lifespan)


@app.exception_handler(sqlite3.Error)
async def database_error(_request: Request, error: sqlite3.Error) -> JSONResponse:
    logger.error("Database operation failed", exc_info=error)
    return JSONResponse(status_code=500, content={"detail": "Unable to access saved data."})


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html", media_type="text/html")


app.include_router(notes.router)
app.include_router(action_items.router)
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
