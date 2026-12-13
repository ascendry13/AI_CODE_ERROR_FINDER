# About — AI Code Error Finder

## 1. Problem Statement
Developers and students frequently lose time debugging syntax mistakes, typos, off-by-one loops, and null-reference bugs across multiple languages. Traditional linters report errors without generating a minimal, ready-to-apply patch, while pasting code into generic chat windows lacks inline IDE squiggles, diff views, and syntax verification.

## 2. Objectives
- Provide an IDE-like browser experience using Monaco Editor and Monaco DiffEditor with zero frontend build step.
- Support any programming language (with 17 tailored themes and starter buggy examples) via Google's Gemini API.
- Enforce strict security: keep API keys server-side, defend against prompt injection, rate-limit requests, and never execute user code.
- Validate repaired snippets using non-executing syntax tools (`ast.parse`, `node --check`, `gcc`, `g++`, `php -l`, `gofmt`).

## 3. Methodology
1. **Prompt & Structured Output (`app/prompts.py`, `app/llm.py`):** User code is wrapped in `<USER_CODE>...</USER_CODE>` boundaries and sent to Gemini's OpenAI-compatible endpoint (`temperature=0.1`, `response_format={"type": "json_object"}`). Invalid JSON triggers one automatic retry.
2. **Model Selection & Fallback (`app/llm.py`):** Uses `LLM_MODEL` (default `gemini-2.5-flash`) and automatically falls back through `gemini-3.5-flash-lite`, `gemini-flash-latest`, and `gemini-2.5-flash-lite` if a model returns HTTP 404.
3. **Non-Executing Validation (`app/validators.py`):** Writes `fixed_code` to an isolated `TemporaryDirectory` and runs syntax-only checks with a 5-second timeout.
4. **IDE Feedback (`static/`):** Maps returned `{line, column, severity, message, fix}` items to Monaco markers, gutter icons, a clickable Problems list, and a side-by-side diff with Apply Fix and Undo.

## 4. Architecture & Modules
- `app/main.py`: FastAPI routes (`/`, `/health`, `/fix`), input validation (max 8,000 chars), HTTP error mapping.
- `app/llm.py`: Async `httpx` client, `/models` discovery, JSON parsing, single retry.
- `app/prompts.py`: System/user prompt templates with prompt-injection defence.
- `app/validators.py`: `ast.parse` and subprocess syntax checks + `difflib` `changed_lines`.
- `app/security.py`: Sliding-window per-IP rate limiter (20 req/min), key checks, error sanitization.
- `static/`: `index.html`, `style.css`, `themes.js` (17 language themes), `scene.js` (Three.js 3D background), `app.js` (Monaco + DiffEditor + Problems panel).

## 5. Tech Stack
Python 3.11, FastAPI, Uvicorn, HTTPX, Pydantic, Monaco Editor, Three.js, Docker, Render, pytest.

## 6. Limitations
- Single-snippet scope (8,000-character limit).
- Validators check syntax only, not runtime semantics.
- Dependent on external Gemini API availability and free-tier quotas.

## 7. Conclusion
AI Code Error Finder combines the ergonomics of a desktop IDE with LLM-assisted repair, deterministic syntax verification, and modern 3D web visuals in a lightweight, deployable package.
