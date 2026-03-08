from fastapi import APIRouter, HTTPException, Depends, Query
from models.schemas import HistoryListResponse, HistoryItem
from database.db import get_db, fetch_history, fetch_history_count, delete_history_item, clear_session_history
from typing import Optional
from datetime import datetime

router = APIRouter()


@router.get("/", response_model=HistoryListResponse)
async def get_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session_id: Optional[str] = Query(default=None),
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

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch history: {str(e)}")


@router.delete("/{item_id}")
async def delete_history(item_id: int, db=Depends(get_db)):
    """Delete a specific history item."""
    try:
        await delete_history_item(db, item_id)
        return {"message": "History item deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete: {str(e)}")


@router.delete("/session/{session_id}")
async def clear_session(session_id: str, db=Depends(get_db)):
    """Clear all history for a specific session."""
    try:
        await clear_session_history(db, session_id)
        return {"message": f"Session {session_id} history cleared"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear session: {str(e)}")
