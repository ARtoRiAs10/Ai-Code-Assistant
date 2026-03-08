from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class CodeAnalysisRequest(BaseModel):
    code: str
    question: str
    language: Optional[str] = None
    session_id: Optional[str] = None


class CodeAnalysisResponse(BaseModel):
    answer: str
    detected_language: str
    session_id: str
    tokens_used: Optional[int] = None


class LanguageDetectionRequest(BaseModel):
    code: str


class LanguageDetectionResponse(BaseModel):
    language: str
    confidence: str


class HistoryItem(BaseModel):
    id: int
    session_id: str
    code_snippet: str
    question: str
    answer: str
    detected_language: str
    created_at: datetime

    class Config:
        from_attributes = True


class HistoryListResponse(BaseModel):
    items: List[HistoryItem]
    total: int


class ConversationMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str


class ConversationRequest(BaseModel):
    code: str
    messages: List[ConversationMessage]
    language: Optional[str] = None
    session_id: Optional[str] = None
