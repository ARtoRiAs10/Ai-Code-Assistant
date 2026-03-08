import httpx
import os
import json
from typing import List, Dict, Optional

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
DEFAULT_MODEL = os.getenv("AI_MODEL", "stepfun/step-3.5-flash:free")
FRONTEND_URL=os.getenv("FRONTEND_URL", "http://localhost:3000")

LANGUAGE_MAP = {
    "python": ["def ", "import ", "print(", "class ", "elif ", "lambda ", "async def", "pip"],
    "javascript": ["const ", "let ", "var ", "function ", "=>", "console.log", "require(", "module.exports"],
    "typescript": ["interface ", ": string", ": number", ": boolean", "type ", "enum ", "<T>", "as const"],
    "java": ["public class", "System.out", "void ", "String[] args", "import java", "@Override", "extends "],
    "cpp": ["#include", "std::", "cout <<", "int main()", "->", "nullptr", "vector<", "template<"],
    "c": ["#include <stdio", "printf(", "malloc(", "struct ", "typedef ", "int main("],
    "rust": ["fn main()", "let mut ", "impl ", "use std::", "match ", "Result<", "Option<", "println!"],
    "go": ["package main", "func ", "fmt.Print", "import (", ":=", "goroutine", "chan ", "go func"],
    "ruby": ["def ", "end\n", "puts ", "require ", "attr_", "do |", ".each", "class "],
    "php": ["<?php", "echo ", "$", "->", "function ", "namespace ", "use \\", "array("],
    "swift": ["var ", "let ", "func ", "import Swift", "guard let", "if let ", "@IBOutlet", "class "],
    "kotlin": ["fun ", "val ", "var ", "import kotlin", "data class", "companion object", "?."],
    "html": ["<!DOCTYPE", "<html", "<div", "<body", "<head", "<script", "<style", "href="],
    "css": ["{", "margin:", "padding:", "color:", "font-size:", "display:", "@media", "border:"],
    "sql": ["SELECT ", "FROM ", "WHERE ", "INSERT INTO", "CREATE TABLE", "UPDATE ", "DELETE FROM", "JOIN "],
    "bash": ["#!/bin/bash", "echo ", "if [", "for ", "while ", "grep ", "chmod ", "export "],
    "json": ['{"', '":', '},', '"[', '"]'],
    "yaml": ["---\n", "  - ", ": \n", "apiVersion:", "kind:", "spec:", "metadata:"],
}


def detect_language(code: str) -> str:
    """Heuristic language detection from code content."""
    code_lower = code.lower()
    scores: Dict[str, int] = {}
    for lang, patterns in LANGUAGE_MAP.items():
        score = sum(1 for p in patterns if p.lower() in code_lower)
        if score > 0:
            scores[lang] = score
    if not scores:
        return "unknown"
    return max(scores, key=scores.get)


def build_system_prompt(language: str) -> str:
    return f"""You are an expert software engineer and code reviewer specializing in {language if language != 'unknown' else 'multiple programming languages'}.

Your role is to:
- Analyze code snippets with deep technical expertise
- Explain bugs clearly with root causes and fixes
- Suggest improvements following best practices
- Detect performance bottlenecks and security issues
- Provide concise, actionable answers

When analyzing code:
1. Be precise and technically accurate
2. Show fixed code snippets when relevant
3. Explain the "why" behind issues
4. Use clear formatting with code blocks
5. Mention language-specific idioms when applicable

Always respond in a developer-friendly tone: direct, helpful, and educational."""


async def analyze_code(
    code: str,
    question: str,
    language: str,
    session_id: Optional[str] = None,
    conversation_history: Optional[List[Dict]] = None
) -> Dict:
    """Send code + question to OpenRouter and return the analysis."""
    if not OPENROUTER_API_KEY:
        raise ValueError("OPENROUTER_API_KEY environment variable is not set")

    system_prompt = build_system_prompt(language)

    user_message = f"""Here is the code to analyze:

```{language}
{code}
```

Question: {question}"""

    messages = []
    if conversation_history:
        messages.extend(conversation_history)
    messages.append({"role": "user", "content": user_message})

    payload = {
        "model": DEFAULT_MODEL,
        "messages": [{"role": "system", "content": system_prompt}] + messages,
        "max_tokens": 2048,
        "temperature": 0.2,
    }

    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{OPENROUTER_BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": FRONTEND_URL,
                "X-Title": "AI Code Assistant",
            },
            json=payload,
        )
        response.raise_for_status()
        data = response.json()

    answer = data["choices"][0]["message"]["content"]
    tokens_used = data.get("usage", {}).get("total_tokens")

    return {
        "answer": answer,
        "tokens_used": tokens_used,
        "model": data.get("model", DEFAULT_MODEL),
    }


async def detect_language_ai(code: str) -> Dict:
    """Use AI to detect programming language with confidence."""
    if not OPENROUTER_API_KEY:
        detected = detect_language(code)
        return {"language": detected, "confidence": "medium"}

    prompt = f"""Identify the programming language of this code snippet. Respond ONLY with a JSON object like:
{{"language": "python", "confidence": "high"}}

Confidence levels: high, medium, low.

Code:
```
{code[:500]}
```"""

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(
            f"{OPENROUTER_BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
                "HTTP-Referer": FRONTEND_URL,
                "X-Title": "AI Code Assistant",
            },
            json={
                "model": DEFAULT_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "max_tokens": 50,
                "temperature": 0,
            },
        )
        response.raise_for_status()
        data = response.json()

    raw = data["choices"][0]["message"]["content"].strip()
    try:
        # strip markdown fences if any
        raw = raw.replace("```json", "").replace("```", "").strip()
        result = json.loads(raw)
        return result
    except Exception:
        detected = detect_language(code)
        return {"language": detected, "confidence": "medium"}
