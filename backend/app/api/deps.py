"""Dependency wiring. Routers depend on these factories, never on concrete
env reads or global singletons — tests override them with fakes."""
from fastapi import Request

from app.infrastructure.db import HistoryRepository
from app.infrastructure.llm import OpenRouterClient


def get_settings(request: Request):
    return request.app.state.settings


def get_repository(request: Request) -> HistoryRepository:
    return request.app.state.repository


def get_llm(request: Request) -> OpenRouterClient:
    return request.app.state.llm
