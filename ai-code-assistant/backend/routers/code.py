import uuid

from fastapi import APIRouter, Depends, HTTPException

from database.db import get_db, insert_history
from models.schemas import (
    CodeAnalysisRequest,
    CodeAnalysisResponse,
    ConversationRequest,
    LanguageDetectionRequest,
    LanguageDetectionResponse,
)
from services.openrouter import analyze_code, detect_language, detect_language_ai

router = APIRouter()


@router.post("/analyze", response_model=CodeAnalysisResponse)
async def analyze_code_endpoint(request: CodeAnalysisRequest, db=Depends(get_db)):
    """Analyze code and answer the developer's question."""
    try:
        # Detect language if not provided
        language = request.language
        if not language or language == "auto":
            detect_result = await detect_language_ai(request.code)
            language = detect_result.get("language", "unknown")
        
        # Generate session ID if not provided
        session_id = request.session_id or str(uuid.uuid4())

        # Get AI analysis
        result = await analyze_code(
            code=request.code,
            question=request.question,
            language=language,
        )

        # Save to history
        await insert_history(
            db=db,
            session_id=session_id,
            code_snippet=request.code,
            question=request.question,
            answer=result["answer"],
            detected_language=language,
        )

        return CodeAnalysisResponse(
            answer=result["answer"],
            detected_language=language,
            session_id=session_id,
            tokens_used=result.get("tokens_used"),
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except (OSError, RuntimeError):
        raise HTTPException(status_code=502, detail="Upstream analysis failed")


@router.post("/detect-language", response_model=LanguageDetectionResponse)
async def detect_language_endpoint(request: LanguageDetectionRequest):
    """Detect the programming language of a code snippet."""
    try:
        result = await detect_language_ai(request.code)
        return LanguageDetectionResponse(
            language=result.get("language", "unknown"),
            confidence=result.get("confidence", "low"),
        )
    except (OSError, ValueError, RuntimeError):
        # Fallback to heuristic detection
        language = detect_language(request.code)
        return LanguageDetectionResponse(language=language, confidence="medium")


@router.post("/conversation")
async def conversation_endpoint(request: ConversationRequest, db=Depends(get_db)):
    """Multi-turn conversation about a code snippet."""
    try:
        language = request.language
        if not language or language == "auto":
            detect_result = await detect_language_ai(request.code)
            language = detect_result.get("language", "unknown")

        session_id = request.session_id or str(uuid.uuid4())

        # Convert messages to the format expected by OpenRouter
        conversation_history = [
            {"role": msg.role, "content": msg.content}
            for msg in request.messages[:-1]  # exclude the last user message
        ]

        last_message = request.messages[-1].content if request.messages else "Explain this code"

        result = await analyze_code(
            code=request.code,
            question=last_message,
            language=language,
            conversation_history=conversation_history,
        )

        # Save to history
        await insert_history(
            db=db,
            session_id=session_id,
            code_snippet=request.code,
            question=last_message,
            answer=result["answer"],
            detected_language=language,
        )

        return {
            "answer": result["answer"],
            "detected_language": language,
            "session_id": session_id,
            "tokens_used": result.get("tokens_used"),
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except (OSError, RuntimeError):
        raise HTTPException(status_code=502, detail="Upstream analysis failed")
