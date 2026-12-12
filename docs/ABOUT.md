# Project About Details — AI Code Error Finder

## 1. Problem Statement
Beginners and developers frequently encounter small but frustrating Python syntax errors and typos (such as `pritn` instead of `print`, missing colons `:`, unclosed brackets/quotes, inconsistent indentation, or using `=` instead of `==` in conditions). Standard linters report where parsing failed, but do not always provide a ready-to-paste corrected snippet.

## 2. Objectives
- Build an end-to-end Python code repair system powered by a fine-tuned `Salesforce/codet5-small` sequence-to-sequence model.
- Provide deterministic post-processing (`core/analysis.py`) that validates outputs with `ast.parse`, computes changed line numbers, and generates human-readable explanations.
- Expose the model via a production-ready FastAPI backend and a responsive dark-theme web UI, deployable as a single Docker container on Hugging Face Spaces.
- Retain the Tkinter desktop GUI as an optional local interface.

## 3. Methodology
1. **Synthetic Dataset Generation (`utils/generate_data.py`):** Generates 8,000 `(buggy -> fixed)` Python pairs from 30 code templates across 6 mutation families (typos, missing `:`, missing closing brackets, missing single/double quotes, indentation errors including spaces/tabs, and `=` vs `==`), split 80/10/10 into `train.json` (6,400), `val.json` (800), and `test.json` (800).
2. **Fine-Tuning (`model/train.py`):** Fine-tunes `Salesforce/codet5-small` with `DataCollatorForSeq2Seq` (`label_pad_token_id=-100`), AdamW (`lr=5e-5`), and validation-loss checkpointing.
3. **Inference & Verification (`model/infer.py`, `core/analysis.py`):** Uses beam search (`num_beams=4`) to generate `fixed_code`, verifies syntax with `ast.parse`, computes 1-based `changed_lines` via `difflib.SequenceMatcher`, and synthesizes an explanation.

## 4. Architecture & Modules
- `core/analysis.py`: Pure-Python syntax error detection, diffing, and explanation generation.
- `utils/generate_data.py` & `utils/preprocessor.py`: Synthetic dataset creation, cleaning, deduplication, and splitting.
- `model/train.py`, `model/infer.py`, `model/evaluate.py`: Training loop, Hub/local inference API, and test-set evaluation.
- `backend/app.py`: FastAPI server (`/health`, `/fix`, static frontend mount, validation, timeout, CORS).
- `frontend/`: Responsive dark-theme HTML/CSS/JS UI.
- `gui/` & `main.py`: Optional Tkinter desktop interface.

## 5. Tech Stack
Python 3.10, PyTorch, Hugging Face `transformers==4.41.2`, `tokenizers==0.19.1`, `datasets`, `huggingface_hub`, FastAPI, Uvicorn, HTML/CSS/JS, Tkinter, pytest, Docker, GitHub Actions.

## 6. Results
Metrics are recorded in `model/eval_results.json` after running `python model/evaluate.py`:
- Test samples: `pending training`
- Exact match: `pending training`
- Valid Python output: `pending training`

## 7. Limitations
- Trained on synthetic errors only; does not fix semantic/logic bugs or runtime exceptions unrelated to syntax/typos.
- Python-only; 256-token model limit (4,000-character API limit).

## 8. Conclusion
AI Code Error Finder demonstrates a complete, testable, and deployable ML engineering workflow—from synthetic data generation and seq2seq fine-tuning to AST-verified inference, FastAPI serving, CI testing, and cloud deployment.
