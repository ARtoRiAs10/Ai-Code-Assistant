# 🤖 AI Code Assistant

A full-stack AI-powered developer tool for code analysis, bug detection, and improvement suggestions.

## Tech Stack

| Layer     | Technology                                   |
|-----------|----------------------------------------------|
| Frontend  | Next.js 14, TypeScript, Tailwind CSS, Monaco Editor |
| Backend   | FastAPI, Python, aiosqlite                   |
| AI        | OpenRouter API (claude-3-haiku by default)   |
| Database  | SQLite (via aiosqlite)                       |



## Features

- **Monaco Editor** — VS Code-quality editor with syntax highlighting
- **Language Detection** — Heuristic + AI-powered auto-detection for 18+ languages
- **Multi-turn Chat** — Maintain conversation context about code
- **Quick Prompts** — One-click: explain, find bugs, improve, add tests, optimize
- **Code History** — Persistent SQLite storage of all analyses
- **Session Tracking** — UUID-based session management
- **Markdown Rendering** — Formatted AI responses with code blocks
- **Terminal Aesthetic** — Dark, developer-friendly UI

---

## Resume Highlights

- **Full-stack architecture** (Next.js + FastAPI + SQLite)
- **AI integration** via OpenRouter (multi-model support)
- **REST API design** with Pydantic validation
- **Async Python** (aiosqlite, httpx, FastAPI)
- **TypeScript** frontend with Monaco Editor
- **Language-agnostic** code analysis (18+ languages)
