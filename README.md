# AI Code Error Finder

An IDE-style web app that detects syntax, runtime, and logic errors in **any programming language** using the **Gemini API**, marks errors inline in Monaco Editor, displays a side-by-side diff with one-click Apply/Undo, and verifies fixed code with non-executing syntax validators.

- **Live Demo:** `[Add your Render URL here after deploying]`

## Features
- **IDE-Style Monaco Editor:** Syntax highlighting, line numbers, minimap, bracket matching, red/yellow inline squiggles, hover tooltips with suggested fixes, gutter icons, and a clickable **Problems** panel.
- **Side-by-Side Diff & One-Click Repair:** Monaco `DiffEditor` highlights changed lines with **Apply Fix**, **Undo**, and **Copy** controls plus a plain-language explanation.
- **17 Language Themes + 3D Animated UI:** Selecting Python, JavaScript, TypeScript, Java, C, C++, C#, Go, Rust, PHP, Ruby, Kotlin, Swift, SQL, HTML, CSS, or Auto-detect smoothly updates the accent palette, header, starter buggy snippet, and Three.js 3D background geometry.
- **Dynamic Gemini Flash Discovery:** Uses Gemini's OpenAI-compatible endpoint (`https://generativelanguage.googleapis.com/v1beta/openai/`), lists available models, selects a fast free-tier Flash model automatically, and retries once on malformed JSON.
- **Non-Executing Syntax Validation:** Best-effort syntax checking on the fixed code without ever running user code (`ast.parse`, `node --check`, `gcc`/`g++ -fsyntax-only`, `php -l`, `gofmt -e`).
- **Security & Rate Limiting:** Server-side `.env` key handling (never exposed to the browser), prompt-injection boundaries (`<USER_CODE>`), and a 20 req/min per-IP rate limit.

## Architecture

```mermaid
flowchart LR
    B["Browser (Monaco Editor + DiffEditor + Three.js 3D)"] -->|POST /fix| API["FastAPI (app/main.py)"]
    API -->|Rate Limit 20/min| SEC["app/security.py"]
    API -->|Structured JSON + Retry| LLM["Gemini API (app/llm.py + app/prompts.py)"]
    API -->|Syntax Check (No Exec)| VAL["app/validators.py"]
    VAL -->|ast.parse / node / gcc / g++ / php / gofmt| TMP["Temp Dir (5s timeout)"]
    API -->|Diagnostics + Diff + Validation| B
```

## Tech Stack
- **Backend:** Python 3.11, FastAPI, Uvicorn, HTTPX, Pydantic, python-dotenv
- **LLM:** Google Gemini API (OpenAI-compatible endpoint, `temperature=0.1`, structured JSON)
- **Frontend:** Vanilla HTML/CSS/JS, Monaco Editor (`0.52.0`), Three.js (`0.149.0`)
- **Validators:** `ast.parse`, `node --check`, `gcc -fsyntax-only`, `g++ -fsyntax-only`, `php -l`, `gofmt -e`
- **Testing & Deployment:** `pytest`, Docker, Render (`render.yaml`)

## Quick Start (Local)

1. Get a free Gemini API key at [https://aistudio.google.com/apikey](https://aistudio.google.com/apikey).
2. Run the one-click setup script in PowerShell:
   ```powershell
   .\run.ps1
   ```
   On first run, `run.ps1` creates `.env` from `.env.example`. Paste your `LLM_API_KEY` into `.env` and run `.\run.ps1` again to launch at `http://127.0.0.1:8001`.

Or run manually:
```powershell
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env   # then add your LLM_API_KEY
uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```

## API Documentation

### `GET /health`
Returns server status and whether `LLM_API_KEY` is configured (never exposes the key):
```json
{
  "status": "ok",
  "api_key_configured": true,
  "model": "auto (Gemini Flash)"
}
```

### `POST /fix`
Request:
```json
{
  "code": "for i in range(3)\n    pritn(i)",
  "language": "python"
}
```
Response:
```json
{
  "language": "python",
  "errors": [
    {
      "line": 1,
      "column": 18,
      "severity": "error",
      "message": "Missing colon after for-loop header",
      "fix": "Add ':' at the end of line 1"
    }
  ],
  "fixed_code": "for i in range(3):\n    print(i)",
  "explanation": "Added the missing ':' and fixed the 'pritn' typo.",
  "changed_lines": [1, 2],
  "validation": {
    "checked": true,
    "valid": true,
    "tool": "ast.parse",
    "message": "Syntax is valid"
  }
}
```

## Supported Languages & Validation
- **Editor & LLM Analysis (17 modes):** Auto-detect, Python, JavaScript, TypeScript, Java, C, C++, C#, Go, Rust, PHP, Ruby, Kotlin, Swift, SQL, HTML, CSS.
- **Syntax Validators:** Python (`ast.parse`), JavaScript (`node --check`), C (`gcc -fsyntax-only`), C++ (`g++ -fsyntax-only`), PHP (`php -l`), Go (`gofmt -e`). All run in an isolated temp directory with a 5-second timeout and **never execute user code**. If a tool is missing, `checked` is `false` with `"validator not available for this language"`.

## Deployment (Render Free Docker Service)
1. Push this repository to GitHub.
2. In [Render](https://render.com), click **New -> Blueprint** (or **Web Service -> Docker**) and connect your repository (uses [render.yaml](render.yaml) and [Dockerfile](Dockerfile)).
3. Set the `LLM_API_KEY` environment variable in Render's dashboard.
4. Deploy and verify `https://<your-app>.onrender.com/health` returns `"api_key_configured": true`.
5. Test analyzing a snippet in the UI, then add your live URL at the top of this README.
> **Note:** Render's free tier sleeps after inactivity; the first request after sleep can take ~50 seconds to wake up.

## Limitations
- **LLM accuracy:** Hosted LLMs can occasionally miss subtle bugs or suggest imperfect fixes; always review the diff before applying.
- **Syntax-only validation:** Local validators check syntax only—they do not run unit tests or catch semantic/business-logic bugs.
- **Single-file snippets:** Inputs are capped at 8,000 characters; multi-file project context is out of scope.
- **Free-tier limits:** Subject to Gemini API free-tier rate limits and Render free-tier cold starts.

## Future Work
- Multi-file / repository context uploads
- Optional unit-test generation alongside fixes
- Custom user-configurable lint rules

## License
MIT — see [LICENSE](LICENSE).
