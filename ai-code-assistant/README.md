# 🤖 AI Code Assistant

A full-stack AI-powered developer tool for code analysis, bug detection, and improvement suggestions.

## Tech Stack

| Layer     | Technology                                   |
|-----------|----------------------------------------------|
| Frontend  | Next.js 14, TypeScript, Tailwind CSS, Monaco Editor |
| Backend   | FastAPI, Python, aiosqlite                   |
| AI        | OpenRouter API (claude-3-haiku by default)   |
| Database  | SQLite (via aiosqlite)                       |

---

## Directory Structure

```
ai-code-assistant/
├── frontend/                        # Next.js 14 App Router
│   ├── app/
│   │   ├── globals.css              # Terminal-themed global styles
│   │   ├── layout.tsx               # Root layout
│   │   └── page.tsx                 # Main app page (3-panel layout)
│   ├── components/
│   │   ├── CodeEditor.tsx           # Monaco editor with language selector
│   │   ├── ChatPanel.tsx            # AI conversation UI
│   │   └── HistoryPanel.tsx         # Collapsible history sidebar
│   ├── lib/
│   │   └── api.ts                   # Typed API client
│   ├── next.config.js               # Proxy rewrites → backend
│   ├── tailwind.config.js
│   ├── tsconfig.json
│   └── package.json
│
├── backend/                         # FastAPI Python app
│   ├── main.py                      # App entry point + CORS
│   ├── routers/
│   │   ├── code.py                  # /api/code/analyze, /detect-language, /conversation
│   │   └── history.py               # /api/history CRUD
│   ├── models/
│   │   └── schemas.py               # Pydantic request/response models
│   ├── services/
│   │   └── openrouter.py            # OpenRouter AI client + heuristic language detection
│   ├── database/
│   │   └── db.py                    # SQLite schema, queries
│   ├── requirements.txt
│   └── .env.example
│
└── README.md
```

---

## Setup & Running

### 1. Backend

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your OPENROUTER_API_KEY

# Run the server
uvicorn main:app --reload --port 8000
```

The API will be available at: http://localhost:8000  
Interactive docs: http://localhost:8000/docs

### 2. Frontend

```bash
cd frontend

# Install dependencies
npm install

# Configure environment (optional)
cp .env.example .env.local

# Run dev server
npm run dev
```

The app will be available at: http://localhost:3000

---

## Getting an OpenRouter API Key

1. Go to [https://openrouter.ai/keys](https://openrouter.ai/keys)
2. Create a free account
3. Generate an API key
4. Set it in `backend/.env`:
   ```
   OPENROUTER_API_KEY=sk-or-...
   ```

---

## Available AI Models (via OpenRouter)

Change the model in `backend/.env`:

```env
AI_MODEL=anthropic/claude-3-haiku       # Fast, cheap (default)
AI_MODEL=openai/gpt-4o-mini             # OpenAI alternative
AI_MODEL=mistralai/mistral-7b-instruct  # Free tier available
AI_MODEL=anthropic/claude-3-5-sonnet    # Most capable
```

---

## API Endpoints

### POST `/api/code/analyze`
Analyze code and answer a question.

```json
{
  "code": "def foo(): ...",
  "question": "What bugs exist?",
  "language": "python",
  "session_id": "optional-uuid"
}
```

### POST `/api/code/detect-language`
Detect programming language from a code snippet.

```json
{ "code": "const x = () => {}" }
```

### POST `/api/code/conversation`
Multi-turn conversation about code.

### GET `/api/history`
Fetch paginated analysis history.

### DELETE `/api/history/{id}`
Delete a specific history item.

---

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
