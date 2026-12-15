"""SQLite persistence behind a repository interface.

Routers depend on HistoryRepository, not on aiosqlite or SQL strings, so the
store can be swapped (Postgres in production) without touching the API layer.
All queries are parameterised (OWASP A03: no SQL injection).
"""
from contextlib import asynccontextmanager

import aiosqlite

_SCHEMA = """
CREATE TABLE IF NOT EXISTS code_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    code_snippet TEXT NOT NULL,
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    detected_language TEXT NOT NULL DEFAULT 'unknown',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_session_id ON code_history(session_id);
CREATE INDEX IF NOT EXISTS idx_created_at ON code_history(created_at);
"""


class HistoryRepository:
    def __init__(self, db_path: str):
        self.db_path = db_path

    @asynccontextmanager
    async def _connect(self):
        async with aiosqlite.connect(self.db_path) as conn:
            conn.row_factory = aiosqlite.Row
            yield conn

    async def init(self) -> None:
        async with self._connect() as db:
            await db.executescript(_SCHEMA)
            await db.commit()

    async def insert(self, *, session_id, code_snippet, question, answer, detected_language) -> int:
        async with self._connect() as db:
            cur = await db.execute(
                "INSERT INTO code_history (session_id, code_snippet, question, answer, detected_language)"
                " VALUES (?, ?, ?, ?, ?)",
                (session_id, code_snippet, question, answer, detected_language),
            )
            await db.commit()
            return cur.lastrowid

    async def fetch(self, *, limit=20, offset=0, session_id=None) -> list[dict]:
        q = "SELECT * FROM code_history"
        params: list = []
        if session_id:
            q += " WHERE session_id = ?"; params.append(session_id)
        q += " ORDER BY created_at DESC LIMIT ? OFFSET ?"; params += [limit, offset]
        async with self._connect() as db:
            rows = await (await db.execute(q, params)).fetchall()
            return [dict(r) for r in rows]

    async def count(self, *, session_id=None) -> int:
        q, params = "SELECT COUNT(*) AS cnt FROM code_history", []
        if session_id:
            q += " WHERE session_id = ?"; params.append(session_id)
        async with self._connect() as db:
            row = await (await db.execute(q, params)).fetchone()
            return row["cnt"] if row else 0

    async def delete(self, item_id: int) -> None:
        async with self._connect() as db:
            await db.execute("DELETE FROM code_history WHERE id = ?", (item_id,))
            await db.commit()

    async def clear_session(self, session_id: str) -> None:
        async with self._connect() as db:
            await db.execute("DELETE FROM code_history WHERE session_id = ?", (session_id,))
            await db.commit()
