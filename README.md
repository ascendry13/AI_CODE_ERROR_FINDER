# AI Code Error Finder

A full-stack Python code repair web app (FastAPI + fine-tuned `Salesforce/codet5-small`) that detects syntax errors, generates fixes, highlights changed lines, and validates outputs with Python's `ast` parser.

- **Live Demo:** `[Pending deployment — add your Hugging Face Space URL here]`
- **Screenshots:** `[Add screenshot of the web UI after deployment]`

## Features
- **Fine-tuned CodeT5-small** sequence-to-sequence model (`fix: <code>` -> repaired Python)
- **FastAPI Backend (`backend/app.py`)** with `GET /health`, `POST /fix`, input validation (max 4,000 chars), inference timeout protection, CORS, and Hugging Face Hub weight loading via `MODEL_REPO`
- **Responsive Dark-Theme Web UI (`frontend/`)** with one-click example snippets, loading state, side-by-side original vs. fixed diff highlighting, `Valid Python` AST badge, explanation summary, and copy button
- **Pure-Python Analysis (`core/analysis.py`)** for `ast.parse` syntax checking, 1-based line diffing, and human-readable change explanations
- **Optional Local Desktop App (`main.py` + `gui/`)** powered by Tkinter, sharing the same `core/` and `model/` backend

## Architecture

```mermaid
flowchart LR
    U["User Browser / Tkinter GUI"] -->|POST /fix| API["FastAPI Backend (backend/app.py)"]
    API -->|serves static UI| FE["Static Frontend (frontend/)"]
    API -->|calls| INF["Inference (model/infer.py)"]
    INF -->|loads weights| W["Local model/saved_model OR HF Hub (MODEL_REPO)"]
    INF -->|runs| T5["CodeT5-small (transformers==4.41.2)"]
    INF -->|validates & diffs| CORE["core/analysis.py (ast.parse + SequenceMatcher)"]
    CORE -->|JSON response| API
```

## Tech Stack
- **Model & Training:** Python 3.10, PyTorch, Hugging Face `transformers==4.41.2`, `tokenizers==0.19.1`, `datasets`, `sentencepiece`
- **Backend:** FastAPI, Uvicorn, Pydantic
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (zero build step)
- **Desktop (Optional):** Tkinter
- **Testing & CI:** `pytest`, `httpx`, GitHub Actions

## Local Setup

```bash
git clone https://github.com/ascendry13/AI_CODE_ERROR_FINDER.git
cd AI_CODE_ERROR_FINDER
python -m venv venv
venv\Scripts\activate            # Windows (Mac/Linux: source venv/bin/activate)
pip install -r requirements-dev.txt
```

### Run the Web App Locally
```bash
uvicorn backend.app:app --reload
```
Then open `http://127.0.0.1:8000` in your browser.
- If local weights are not in `model/saved_model/`, set `MODEL_REPO=your-username/your-model-repo` before starting Uvicorn.

### Optional: Run the Tkinter Desktop App
```bash
python main.py
```

## API Documentation

### `GET /health`
Returns service and model readiness:
```json
{
  "status": "ok",
  "model_loaded": true,
  "model_error": null
}
```

### `POST /fix`
Request body:
```json
{
  "code": "for i in range(5)\n    pritn(i)"
}
```
Response body:
```json
{
  "fixed_code": "for i in range(5):\n    print(i)",
  "changed_lines": [1, 2],
  "is_valid_python": true,
  "explanation": "Added missing ':' on line 1; Changed 'pritn' to 'print' on line 2; Detected syntax error: expected ':' on line 1"
}
```

## Training & Evaluation
1. **Generate synthetic dataset (8,000 samples):**
   ```bash
   python utils/generate_data.py --n 8000
   ```
2. **Train on Google Colab GPU (recommended):**
   Open `train_colab.ipynb` in Google Colab (T4 GPU), run all cells to train for 5 epochs, evaluate, and download `model/saved_model` and `model/tokenizer`.
3. **Optional local CPU fallback (smaller dataset, 3 epochs):**
   ```powershell
   .\scripts\train_local.ps1
   ```
4. **Evaluate on the held-out test set:**
   ```bash
   python model/evaluate.py
   ```
   Saves metrics to `model/eval_results.json`.

## Results
From `model/eval_results.json`:

| Metric | Value |
|---|---|
| Test samples | pending training |
| Exact match | pending training |
| Valid Python output | pending training |

## Honest Limitations
- **Synthetic training data only:** The model is trained exclusively on synthetic mutations (keyword/builtin typos, missing `:`, missing brackets/quotes, bad indentation, and `=` instead of `==`). Real-world logic bugs, runtime errors, and complex multi-file issues are out of scope.
- **Python-only:** Only Python snippets are supported.
- **Single-snippet scope:** Inputs are limited to 4,000 characters in the API and truncated at 256 tokens by CodeT5-small.

## Future Work
- Fine-tune on real-world bug-fix datasets (e.g., GitHub commit diffs / PyPI bug-fix corpora)
- Add multi-hunk / longer-context support beyond 256 tokens
- Support additional languages in future model checkpoints
- Package as a VS Code extension

## License
MIT — see [LICENSE](LICENSE).
