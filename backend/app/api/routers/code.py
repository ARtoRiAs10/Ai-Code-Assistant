import uuid

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_llm, get_repository
from app.infrastructure.llm import LLMConfigError, LLMUpstreamError
from app.schemas import (
    CodeAnalysisRequest,
    CodeAnalysisResponse,
    ConversationRequest,
    LanguageDetectionRequest,
    LanguageDetectionResponse,
)

router = APIRouter()


async def _resolve_language(llm, request_language, code) -> str:
    if request_language and request_language != "auto":
        return request_language
    return (await llm.detect_language_ai(code)).get("language", "unknown")


@router.post("/analyze", response_model=CodeAnalysisResponse)
async def analyze(request: CodeAnalysisRequest, llm=Depends(get_llm), repo=Depends(get_repository)):
    try:
        language = await _resolve_language(llm, request.language, request.code)
        result = await llm.analyze_code(code=request.code, question=request.question, language=language)
    except LLMConfigError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except LLMUpstreamError:
        raise HTTPException(status_code=502, detail="Upstream analysis failed")
    session_id = request.session_id or str(uuid.uuid4())
    await repo.insert(session_id=session_id, code_snippet=request.code, question=request.question,
                      answer=result["answer"], detected_language=language)
    return CodeAnalysisResponse(answer=result["answer"], detected_language=language,
                                session_id=session_id, tokens_used=result.get("tokens_used"))


@router.post("/detect-language", response_model=LanguageDetectionResponse)
async def detect(request: LanguageDetectionRequest, llm=Depends(get_llm)):
    result = await llm.detect_language_ai(request.code)
    return LanguageDetectionResponse(language=result.get("language", "unknown"),
                                     confidence=result.get("confidence", "low"))


@router.post("/conversation")
async def conversation(request: ConversationRequest, llm=Depends(get_llm), repo=Depends(get_repository)):
    try:
        language = await _resolve_language(llm, request.language, request.code)
        history = [{"role": m.role, "content": m.content} for m in request.messages[:-1]]
        last = request.messages[-1].content if request.messages else "Explain this code"
        result = await llm.analyze_code(code=request.code, question=last, language=language, conversation_history=history)
    except LLMConfigError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except LLMUpstreamError:
        raise HTTPException(status_code=502, detail="Upstream analysis failed")
    session_id = request.session_id or str(uuid.uuid4())
    await repo.insert(session_id=session_id, code_snippet=request.code, question=last,
                      answer=result["answer"], detected_language=language)
    return {"answer": result["answer"], "detected_language": language,
            "session_id": session_id, "tokens_used": result.get("tokens_used")}
