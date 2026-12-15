from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CodeAnalysisRequest(BaseModel):
    code: str = Field(min_length=1, max_length=20000)
    question: str = Field(min_length=1, max_length=2000)
    language: str | None = None
    session_id: str | None = None


class CodeAnalysisResponse(BaseModel):
    answer: str
    detected_language: str
    session_id: str
    tokens_used: int | None = None


class LanguageDetectionRequest(BaseModel):
    code: str = Field(min_length=1, max_length=20000)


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

    model_config = ConfigDict(from_attributes=True)


class HistoryListResponse(BaseModel):
    items: list[HistoryItem]
    total: int


class ConversationMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str = Field(min_length=1, max_length=4000)


class ConversationRequest(BaseModel):
    code: str = Field(min_length=1, max_length=20000)
    messages: list[ConversationMessage] = Field(min_length=1, max_length=20)
    language: str | None = None
    session_id: str | None = None
