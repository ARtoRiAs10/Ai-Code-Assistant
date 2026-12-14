import os

import aiosqlite

DB_PATH = os.getenv("DB_PATH", "./code_assistant.db")


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS code_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                code_snippet TEXT NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                detected_language TEXT NOT NULL DEFAULT 'unknown',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await db.execute("""
            CREATE INDEX IF NOT EXISTS idx_session_id ON code_history(session_id)
        """)
        await db.execute("""
            CREATE INDEX IF NOT EXISTS idx_created_at ON code_history(created_at)
        """)
        await db.commit()


async def get_db():
    db = await aiosqlite.connect(DB_PATH)
    db.row_factory = aiosqlite.Row
    try:
        yield db
    finally:
        await db.close()


async def insert_history(db, session_id: str, code_snippet: str, question: str, answer: str, detected_language: str):
    cursor = await db.execute(
        """INSERT INTO code_history (session_id, code_snippet, question, answer, detected_language)
           VALUES (?, ?, ?, ?, ?)""",
        (session_id, code_snippet, question, answer, detected_language)
    )
    await db.commit()
    return cursor.lastrowid


async def fetch_history(db, limit: int = 50, offset: int = 0, session_id: str | None = None):
    if session_id:
        cursor = await db.execute(
            "SELECT * FROM code_history WHERE session_id = ? ORDER BY created_at DESC LIMIT ? OFFSET ?",
            (session_id, limit, offset)
        )
    else:
        cursor = await db.execute(
            "SELECT * FROM code_history ORDER BY created_at DESC LIMIT ? OFFSET ?",
            (limit, offset)
        )
    rows = await cursor.fetchall()
    return [dict(row) for row in rows]


async def fetch_history_count(db, session_id: str | None = None):
    if session_id:
        cursor = await db.execute(
            "SELECT COUNT(*) as cnt FROM code_history WHERE session_id = ?",
            (session_id,)
        )
    else:
        cursor = await db.execute("SELECT COUNT(*) as cnt FROM code_history")
    row = await cursor.fetchone()
    return row["cnt"] if row else 0


async def delete_history_item(db, item_id: int):
    await db.execute("DELETE FROM code_history WHERE id = ?", (item_id,))
    await db.commit()


async def clear_session_history(db, session_id: str):
    await db.execute("DELETE FROM code_history WHERE session_id = ?", (session_id,))
    await db.commit()
