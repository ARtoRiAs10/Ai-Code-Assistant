"""Thin entry point — all wiring lives in app.main.create_app()."""
from app.main import create_app

app = create_app()
