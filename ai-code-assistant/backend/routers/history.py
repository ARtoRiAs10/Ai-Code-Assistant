import os
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from database.db import (
    clear_session_history,
    delete_history_item,
    fetch_history,
    fetch_history_count,
    get_db,
)
from models.schemas import HistoryItem, HistoryListResponse

router = APIRouter()


@router.get("/", response_model=HistoryListResponse)
async def get_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session_id: str | None = Query(default=None),
    db=Depends(get_db)
):
    """Get paginated code analysis history."""
    try:
        items_raw = await fetch_history(db, limit=limit, offset=offset, session_id=session_id)
        total = await fetch_history_count(db, session_id=session_id)

        items = [
            HistoryItem(
                id=row["id"],
                session_id=row["session_id"],
                code_snippet=row["code_snippet"],
                question=row["question"],
                answer=row["answer"],
                detected_language=row["detected_language"],
                created_at=datetime.fromisoformat(row["created_at"]) if isinstance(row["created_at"], str) else row["created_at"],
            )
            for row in items_raw
        ]

        return HistoryListResponse(items=items, total=total)

    except (OSError, ValueError, RuntimeError):
        raise HTTPException(status_code=500, detail="Failed to fetch history")


def _require_admin(request: Request):
    token = os.getenv("HISTORY_ADMIN_TOKEN", "")
    if token and request.headers.get("X-Admin-Token", "") != token:
        raise HTTPException(status_code=401, detail="admin token required")


@router.delete("/{item_id}")
async def delete_history(item_id: int, request: Request, db=Depends(get_db)):
    _require_admin(request)
    """Delete a specific history item."""
    try:
        await delete_history_item(db, item_id)
        return {"message": "History item deleted successfully"}
    except (OSError, ValueError, RuntimeError):
        raise HTTPException(status_code=500, detail="Failed to delete history item")


@router.delete("/session/{session_id}")
async def clear_session(session_id: str, request: Request, db=Depends(get_db)):
    _require_admin(request)
    """Clear all history for a specific session."""
    try:
        await clear_session_history(db, session_id)
        return {"message": f"Session {session_id} history cleared"}
    except (OSError, ValueError, RuntimeError):
        raise HTTPException(status_code=500, detail="Failed to clear session history")
