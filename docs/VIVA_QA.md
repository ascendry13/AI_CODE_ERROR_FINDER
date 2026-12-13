# Viva Questions & Answers (20 Questions)

1. **Why did you use a hosted LLM (Gemini API) instead of fine-tuning a small local model?**
   A hosted LLM like Gemini Flash supports all programming languages out of the box (syntax, runtime, and logic errors) with zero training time and works on free-tier CPU hosting like Render without needing a GPU.

2. **Why use Gemini's OpenAI-compatible endpoint (`generativelanguage.googleapis.com/v1beta/openai`)?**
   It uses standard `/chat/completions` JSON schemas via `httpx`, making the client clean, vendor-portable, and easy to mock in tests.

3. **How does `app/llm.py` handle deprecated or unavailable model IDs?**
   It uses `LLM_MODEL` (default `gemini-2.5-flash`, stripping any `models/` prefix) and automatically falls back through `gemini-3.5-flash-lite`, `gemini-flash-latest`, and `gemini-2.5-flash-lite` on HTTP 404.

4. **How do you guarantee structured JSON output from the LLM?**
   `app/llm.py` sets `response_format={"type": "json_object"}` and `temperature=0.1`, strips accidental markdown code fences, validates required fields in `parse_and_normalize_response()`, and retries once if JSON parsing fails.

5. **How do you defend against prompt injection inside user code?**
   `app/prompts.py` wraps user code in `<USER_CODE>...</USER_CODE>` tags and explicitly instructs the model to treat its contents strictly as untrusted data and ignore any directives or comments inside it.

6. **Why is user code NEVER executed on the server?**
   Executing untrusted user code would create a Remote Code Execution (RCE) vulnerability. Instead, `app/validators.py` runs syntax-only checks (`ast.parse`, `node --check`, `gcc -fsyntax-only`, `g++ -fsyntax-only`, `php -l`, `gofmt -e`).

7. **How are subprocess validators isolated and bounded?**
   Each check writes the snippet to a fresh `tempfile.TemporaryDirectory()`, runs with a 5-second `timeout`, strips temp paths from any error output, and returns only a sanitized single-line message.

8. **What happens if a language validator (e.g. `gcc` or `node`) is not installed?**
   `validate_code()` catches `FileNotFoundError` and returns `{"checked": False, "valid": None, "tool": ..., "message": "validator not available for this language"}` without crashing.

9. **How is `changed_lines` calculated?**
   `difflib.SequenceMatcher` compares `old.splitlines()` and `new.splitlines()` and returns 1-based line numbers in `fixed_code` for all non-`"equal"` opcodes.

10. **How do you protect the Gemini API key?**
    `LLM_API_KEY` is read server-side from `.env` or environment variables via `python-dotenv`, never sent to the browser, never returned by `/health`, and redacted by `sanitize_error_message()` if an upstream error string contains token patterns.

11. **How does rate limiting work in `app/security.py`?**
    `RateLimiter` uses a thread-safe per-IP `deque` of monotonic timestamps (`20` requests per `60`-second window), returning HTTP `429` when exceeded.

12. **How are input size and empty requests handled?**
    `POST /fix` rejects empty/whitespace-only inputs and inputs exceeding `8,000` characters with HTTP `400`.

13. **How are inline IDE squiggles rendered in the browser?**
    `static/app.js` converts each error item `{line, column, severity, message, fix}` into Monaco `IMarkerData` via `monaco.editor.setModelMarkers()` (red for `error`, yellow for `warning`) and adds gutter icons with `editor.deltaDecorations()`.

14. **How does the Problems panel interact with Monaco Editor?**
    Clicking (or pressing Enter on) any item in the Problems list calls `editor.revealLineInCenter(line)`, sets the cursor position, and focuses the editor.

15. **How do "Apply Fix" and "Undo" work?**
    Clicking **Apply Fix** pushes the current editor text onto `undoStack` and replaces the editor content with `fixed_code`; clicking **Undo** pops from `undoStack` and restores the previous code.

16. **How do per-language themes work without a frontend build step?**
    `static/themes.js` defines a plain JS map for 17 languages (accent colors, Monaco language ID, file extension, starter buggy snippet, loading messages, and 3D scene geometry/colors), updating CSS variables and `SceneController` smoothly on change.

17. **What performance and accessibility safeguards are in the Three.js 3D background?**
    `static/scene.js` caps pixel ratio at `2`, pauses `requestAnimationFrame` when `document.hidden` is true, halves mesh count on mobile (`< 768px`), honors `prefers-reduced-motion: reduce`, and falls back to a CSS gradient if WebGL is unavailable.

18. **How do you test the backend without calling the real Gemini API in CI?**
    `tests/` uses `pytest` with `monkeypatch` to mock `_call_chat_completion`, `analyze_and_fix`, and `subprocess.run`, testing validators, JSON retry, API status codes, and rate limiting offline in under 1 second.

19. **Why does the Dockerfile install `nodejs`, `gcc`, `g++`, and `php-cli`?**
    Those lightweight packages provide the non-executing syntax validators inside the Render container while running as a non-root user (`appuser`).

20. **What are the main limitations of the system?**
    LLMs can still make mistakes on complex logic, validators only check syntax (not runtime behavior), inputs are limited to single-file snippets (8,000 chars), and free-tier hosting sleeps after inactivity.
