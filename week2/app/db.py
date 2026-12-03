import os
import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "app.db"


@contextmanager
def _connection() -> Iterator[sqlite3.Connection]:
    path = Path(os.environ.get("CS146S_WEEK2_DB_PATH") or DB_PATH).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    # SQLite's transaction context commits or rolls back, but closing releases the handle.
    with closing(sqlite3.connect(path)) as connection, connection:
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        yield connection


def init_db() -> None:
    with _connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL,
                created_at TEXT DEFAULT (datetime('now'))
            );
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS action_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                note_id INTEGER,
                text TEXT NOT NULL,
                done INTEGER DEFAULT 0,
                created_at TEXT DEFAULT (datetime('now')),
                FOREIGN KEY (note_id) REFERENCES notes(id)
            );
            """
        )


def _insert_note(connection: sqlite3.Connection, content: str) -> int:
    cursor = connection.execute("INSERT INTO notes (content) VALUES (?)", (content,))
    return int(cursor.lastrowid)


def insert_note(content: str) -> sqlite3.Row:
    with _connection() as connection:
        return _select_note(connection, _insert_note(connection, content))


def list_notes() -> list[sqlite3.Row]:
    with _connection() as connection:
        return connection.execute(
            "SELECT id, content, created_at FROM notes ORDER BY id DESC"
        ).fetchall()


def _select_note(connection: sqlite3.Connection, note_id: int) -> sqlite3.Row | None:
    return connection.execute(
        "SELECT id, content, created_at FROM notes WHERE id = ?", (note_id,)
    ).fetchone()


def get_note(note_id: int) -> sqlite3.Row | None:
    with _connection() as connection:
        return _select_note(connection, note_id)


def save_extraction(items: list[str], note_content: str | None) -> tuple[int | None, list[int]]:
    # Store the optional note and all of its items in the same transaction.
    with _connection() as connection:
        note_id = _insert_note(connection, note_content) if note_content is not None else None
        ids: list[int] = []
        for item in items:
            cursor = connection.execute(
                "INSERT INTO action_items (note_id, text) VALUES (?, ?)",
                (note_id, item),
            )
            ids.append(int(cursor.lastrowid))
        return note_id, ids


def list_action_items(note_id: int | None = None) -> list[sqlite3.Row]:
    query = "SELECT id, note_id, text, done, created_at FROM action_items"
    with _connection() as connection:
        if note_id is None:
            return connection.execute(f"{query} ORDER BY id DESC").fetchall()
        return connection.execute(
            f"{query} WHERE note_id = ? ORDER BY id DESC", (note_id,)
        ).fetchall()


def mark_action_item_done(action_item_id: int, done: bool) -> bool:
    with _connection() as connection:
        cursor = connection.execute(
            "UPDATE action_items SET done = ? WHERE id = ?",
            (int(done), action_item_id),
        )
        return cursor.rowcount > 0


