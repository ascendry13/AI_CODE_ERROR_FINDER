# Viva Questions & Answers (20 Questions)

1. **What problem does AI Code Error Finder solve?**
   It automatically repairs common Python syntax errors and keyword/builtin typos in short code snippets and explains what changed.

2. **Why did you choose `Salesforce/codet5-small` instead of a decoder-only LLM?**
   `codet5-small` (~60M parameters) is an encoder-decoder T5 model pre-trained on code, making it fast to fine-tune on a free Colab T4 GPU and lightweight enough to run on CPU in a free Hugging Face Space.

3. **Why is `transformers==4.41.2` and `tokenizers==0.19.1` pinned?**
   Newer versions of `transformers`/`tokenizers` introduce breaking changes when loading the `codet5-small` tokenizer configuration. Pinning both ensures reproducible loading locally, in Colab, and in Docker.

4. **How is the training dataset created?**
   `utils/generate_data.py` starts from 30 valid Python templates and applies 1–2 synthetic mutations (typos, missing `:`, missing closing brackets, missing single/double quotes, bad indentation, and `=` instead of `==`), producing 8,000 deduplicated pairs.

5. **Why does `build()` in `generate_data.py` call `ast.parse` on mutated code?**
   For mutations marked `needs_break=True` (like missing `:` or missing brackets), `parses(bad)` verifies the mutation actually broke Python syntax so we don't train on no-op or still-valid broken variants.

6. **How are the train, validation, and test splits created?**
   `utils/preprocessor.py` cleans and deduplicates by input string (`clean_pairs`), shuffles deterministically (`seed=42`), and splits 80% train (6,400), 10% validation (800), and 10% test (800).

7. **What prompt prefix is used for CodeT5-small?**
   Every input is prefixed with `"fix: "` during both training (`model/train.py`) and inference (`model/infer.py`).

8. **What does `DataCollatorForSeq2Seq(..., label_pad_token_id=-100)` do?**
   It dynamically pads each batch to the longest sequence in that batch and sets padding tokens in `labels` to `-100` so PyTorch's cross-entropy loss ignores padding positions.

9. **How does `model/train.py` decide which checkpoint to save?**
   After each epoch, it computes average validation loss on `val.json` and saves `model/saved_model` and `model/tokenizer` only when `val_loss < best_val`.

10. **What decoding strategy is used during inference?**
    Beam search with `num_beams=4` and `early_stopping=True` (max 256 tokens), which produces more accurate repairs than greedy decoding.

11. **Why do you validate the model output with `ast.parse`?**
    Neural models can occasionally output syntactically invalid code. `core/analysis.py` runs `ast.parse(fixed_code)` so the API and UI can honestly report `is_valid_python: true/false`.

12. **How are `changed_lines` computed?**
    `core/analysis.py` uses `difflib.SequenceMatcher` on `splitlines()` of the original and fixed code and returns 1-based line numbers in the fixed code where opcodes are not `"equal"`.

13. **How is the explanation generated?**
    `explain_changes()` inspects each modified line pair (checking for added `:`, `=` -> `==`, added brackets/quotes, indentation changes, or single-token typo replacements) and appends any `ast.parse` syntax error message.

14. **Why did you separate `core/analysis.py` from `gui/result_gui.py`?**
    Moving `detect_error`, `changed_lines`, and `explain_changes` into `core/analysis.py` removes Tkinter dependencies from core logic so both the FastAPI backend and the Tkinter GUI share the exact same analysis code.

15. **How does `backend/app.py` load the model without slowing down requests?**
    It uses FastAPI's `lifespan` context manager to call `load_model()` once at startup, caching the model and tokenizer in memory.

16. **How does the app work in Docker without committing large model weights to git?**
    `model/saved_model/` and `model/tokenizer/` are gitignored. In deployment, `MODEL_REPO` is set to a Hugging Face Hub repository ID, and `load_model()` downloads the weights automatically on startup.

17. **How does `backend/app.py` handle bad input or slow inference?**
    It rejects empty/whitespace-only code and inputs over 4,000 characters with HTTP 400, wraps `fix_code` in `asyncio.wait_for` (default 30s) returning HTTP 504 on timeout, and returns HTTP 503 if weights are missing.

18. **What metrics does `model/evaluate.py` measure?**
    It measures **Exact Match** (normalized line-by-line string equality against `test.json` ground truth) and **Valid Python Output** (percentage of predictions that pass `ast.parse`).

19. **How do you test the API and inference without loading a 240MB model in CI?**
    `tests/test_infer.py` and `tests/test_api.py` use `pytest`'s `monkeypatch` to replace `_generate_fix` / `fix_code` with fast deterministic mocks, allowing all 13 tests to run in seconds in GitHub Actions.

20. **What are the main limitations of this system?**
    It is trained only on synthetic Python errors (6 mutation types), supports Python only, and is scoped to single snippets up to 256 tokens (4,000 characters). Real-world logic or runtime bugs are out of scope.
