import os
import sqlite3
from collections.abc import AsyncIterator, Iterator
from contextlib import asynccontextmanager, contextmanager
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException
from fastapi import Path as PathParameter
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, StrictBool, StringConstraints

BASE = Path(__file__).resolve().parent
TaskId = Annotated[int, PathParameter(ge=1, le=2**53 - 1)]


class TaskInput(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
    details: Annotated[str, StringConstraints(strip_whitespace=True, max_length=4000)] = ""
    done: StrictBool = False


class Task(TaskInput):
    id: int


def create_app(storage: Path | None = None) -> FastAPI:
    db_path = storage or Path(os.getenv("TASK_DB", str(BASE / "tasks.sqlite3")))

    @contextmanager
    def connect() -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        with connect() as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "title TEXT NOT NULL, details TEXT NOT NULL, done INTEGER NOT NULL)"
            )
        yield

    app = FastAPI(title="Pocket Planner", lifespan=lifespan)

    def to_task(row: sqlite3.Row) -> Task:
        return Task(
            id=row["id"], title=row["title"], details=row["details"], done=bool(row["done"])
        )

    @app.get("/api/tasks")
    def list_tasks() -> list[Task]:
        with connect() as db:
            return [to_task(row) for row in db.execute("SELECT * FROM tasks ORDER BY id DESC")]

    @app.post("/api/tasks", status_code=201)
    def add_task(payload: TaskInput) -> Task:
        with connect() as db:
            created = db.execute(
                "INSERT INTO tasks (title, details, done) VALUES (?, ?, ?)",
                (payload.title, payload.details, payload.done),
            )
            return Task(id=created.lastrowid, **payload.model_dump())

    @app.put("/api/tasks/{task_id}")
    def update_task(task_id: TaskId, payload: TaskInput) -> Task:
        with connect() as db:
            updated = db.execute(
                "UPDATE tasks SET title = ?, details = ?, done = ? WHERE id = ?",
                (payload.title, payload.details, payload.done, task_id),
            )
            if not updated.rowcount:
                raise HTTPException(404, "Không tìm thấy công việc.")
            return Task(id=task_id, **payload.model_dump())

    @app.delete("/api/tasks/{task_id}", status_code=204)
    def delete_task(task_id: TaskId) -> None:
        with connect() as db:
            deleted = db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            if not deleted.rowcount:
                raise HTTPException(404, "Không tìm thấy công việc.")

    app.mount("/", StaticFiles(directory=BASE / "web", html=True), name="web")
    return app


app = create_app()
