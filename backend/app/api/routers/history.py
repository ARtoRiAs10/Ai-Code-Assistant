from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app.api.deps import get_repository, get_settings
from app.schemas import HistoryItem, HistoryListResponse

router = APIRouter()


def _require_admin(request: Request, settings):
    if settings.history_admin_token and request.headers.get("X-Admin-Token", "") != settings.history_admin_token:
        raise HTTPException(status_code=401, detail="admin token required")


@router.get("/", response_model=HistoryListResponse)
async def get_history(limit: int = Query(default=20, ge=1, le=100), offset: int = Query(default=0, ge=0),
                      session_id: str | None = Query(default=None),
                      repo=Depends(get_repository)):
    rows = await repo.fetch(limit=limit, offset=offset, session_id=session_id)
    items = [HistoryItem(id=r["id"], session_id=r["session_id"], code_snippet=r["code_snippet"],
                         question=r["question"], answer=r["answer"], detected_language=r["detected_language"],
                         created_at=datetime.fromisoformat(r["created_at"]) if isinstance(r["created_at"], str) else r["created_at"])
             for r in rows]
    return HistoryListResponse(items=items, total=await repo.count(session_id=session_id))


@router.delete("/{item_id}")
async def delete_history(item_id: int, request: Request, repo=Depends(get_repository), settings=Depends(get_settings)):
    _require_admin(request, settings)
    await repo.delete(item_id)
    return {"message": "History item deleted successfully"}


@router.delete("/session/{session_id}")
async def clear_session(session_id: str, request: Request, repo=Depends(get_repository), settings=Depends(get_settings)):
    _require_admin(request, settings)
    await repo.clear_session(session_id)
    return {"message": f"Session {session_id} history cleared"}
