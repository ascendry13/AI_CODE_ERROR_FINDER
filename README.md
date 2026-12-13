# AI Code Error Finder

An IDE-style web app that finds and fixes errors in code written in **any programming language**. Paste your code, click **Analyze & Fix**, and see the problems marked inline on the exact lines, a side-by-side diff of the corrected code, and a plain-language explanation. Apply the fix with one click.

**Live demo:** https://ai-code-error-finder.onrender.com
*(Free hosting: the first load after a period of inactivity can take about 50 seconds.)*

---

## Features

- **Any language.** Automatic language detection plus a language selector (Python, JavaScript, TypeScript, Java, C, C++, C#, Go, Rust, PHP, Ruby, Kotlin, Swift, SQL, HTML, CSS).
- **IDE-like editor.** Monaco Editor (the engine behind VS Code) with syntax highlighting, line numbers, and minimap.
- **Inline diagnostics.** Red and yellow squiggles on the exact lines, hover tooltips with the suggested fix, and a clickable **Problems** panel.
- **Corrected code in a diff view.** Original vs. fixed side by side, with **Apply Fix**, **Undo**, and **Copy**.
- **Syntax validation.** The fixed code is checked without ever being executed, for languages whose checker is installed (see below).
- **3D animated UI.** A Three.js background scene with a different theme and 3D shapes for each language. It pauses when the tab is hidden, is lighter on mobile, respects reduced-motion settings, and falls back to a gradient if WebGL is unavailable.
- **Safe by design.** The API key stays on the server, input is size-limited, requests are rate-limited, and user code is treated strictly as data in the prompt.
- **Keyboard shortcut.** `Ctrl+Enter` (or `Cmd+Enter`) runs the analysis.

## How it works

```mermaid
flowchart LR
    A[Browser: Monaco editor + Three.js UI] -->|POST /fix| B[FastAPI backend]
    B --> C[Input checks + rate limiter]
    C --> D[Prompt builder]
    D --> E[Gemini API]
    E --> F[Structured JSON: errors + fixed code]
    F --> G[Syntax validator - no code execution]
    G --> B
    B -->|errors, fixed code, explanation, validation| A
```

1. The browser sends the code and language to `POST /fix`.
2. The backend validates the input, applies the rate limit, and builds a prompt that wraps the user's code as data.
3. The Gemini API (through its OpenAI-compatible endpoint) returns structured JSON: each error with a line number, message and fix, plus the full corrected code.
4. The backend clamps line numbers to the code's length, computes the changed lines, and runs a syntax check on the fixed code where a checker exists.
5. The UI draws the squiggles, fills the Problems panel, and shows the diff.

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, Uvicorn, httpx |
| AI | Google Gemini API (OpenAI-compatible endpoint) |
| Editor | Monaco Editor |
| 3D / UI | Three.js, HTML, CSS, JavaScript (no build step) |
| Validation | `ast`, `node --check`, `gcc`/`g++ -fsyntax-only`, `php -l`, `gofmt -e` |
| Tests | pytest |
| Deployment | Docker, Render |

## Quick start (local)

**Requirements:** Python 3.10+ and a free Gemini API key from https://aistudio.google.com/apikey

```bash
git clone https://github.com/ascendry13/AI_CODE_ERROR_FINDER.git
cd AI_CODE_ERROR_FINDER
pip install -r requirements.txt
```

Create a file named `.env` in the project folder:

```
LLM_API_KEY=your_gemini_api_key
LLM_MODEL=gemini-2.5-flash
```

Then run:

```bash
python run.py
```

The app opens at http://127.0.0.1:8001.

> Never commit `.env` or share your API key. `.env` is already in `.gitignore`.

### Configuration

| Variable | Required | Description |
|---|---|---|
| `LLM_API_KEY` | Yes | Your Gemini API key (read only on the server) |
| `LLM_MODEL` | No | Chat model to use. Default: `gemini-2.5-flash` |
| `LLM_BASE_URL` | No | Default: `https://generativelanguage.googleapis.com/v1beta/openai` |

## API

### `POST /fix`

Request:

```json
{ "code": "def add(a, b)\n    return a + b", "language": "auto" }
```

Response (shape):

```json
{
  "language": "python",
  "errors": [
    { "line": 1, "column": 1, "severity": "error", "message": "Missing ':' after function definition", "fix": "def add(a, b):" }
  ],
  "fixed_code": "def add(a, b):\n    return a + b",
  "explanation": "Added the missing colon on line 1.",
  "changed_lines": [1],
  "validation": { "checked": true, "valid": true, "tool": "ast.parse", "message": "Valid" }
}
```

Limits: code must be non-empty and at most 8,000 characters; 20 requests per minute per IP.

### `GET /health`

Returns the service status and whether an API key is configured (never the key itself).

## Syntax validation

The fixed code is never executed. Where the checker is installed, it is only parsed:

| Language | Checker |
|---|---|
| Python | `ast.parse` |
| JavaScript | `node --check` |
| C / C++ | `gcc` / `g++ -fsyntax-only` |
| PHP | `php -l` |
| Go | `gofmt -e` |

If no checker is available for a language, the UI shows **not checked** instead of guessing.

## Project structure

```
AI_CODE_ERROR_FINDER/
├── run.py              # starts the app
├── app/
│   ├── main.py         # FastAPI routes
│   ├── llm.py          # Gemini client, JSON parsing, retries
│   ├── prompts.py      # prompt templates
│   ├── validators.py   # syntax checks and changed-line diff
│   └── security.py     # rate limiter and secret redaction
├── static/
│   ├── index.html      # page
│   ├── app.js          # editor, markers, diff, Apply/Undo
│   ├── themes.js       # per-language themes and sample snippets
│   ├── scene.js        # Three.js 3D scenes
│   └── style.css
├── tests/              # pytest suite
├── docs/               # ABOUT.md, VIVA_QA.md
├── Dockerfile
└── render.yaml
```

## Run the tests

```bash
pip install -r requirements-dev.txt
pytest -v
```

## Deploy (Render)

1. Push the repo to GitHub.
2. On https://render.com choose **New → Blueprint** and select the repo (it reads `render.yaml`), or create a **Web Service** with the **Docker** runtime.
3. Add the environment variables `LLM_API_KEY` (your key) and optionally `LLM_MODEL`.
4. Deploy, then open `/health` to confirm the service is up.

## Limitations

- The fixes come from a large language model, so they can be wrong. Always review the diff before applying a fix.
- Validation checks syntax only. It does not prove the program behaves correctly.
- Works on single files or snippets, not whole multi-file projects.
- The free Gemini tier has rate limits, and the free Render tier sleeps when idle.

## Future work

- Multi-file project support
- Unit-test generation for the fixed code
- Optional local-model backend
- Additional language validators

## License

MIT. See [LICENSE](LICENSE).