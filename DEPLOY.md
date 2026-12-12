# Deployment Guide — AI Code Error Finder

This guide deploys the **backend + static frontend together** in a single Docker Space on Hugging Face Spaces, with model weights hosted on the Hugging Face Hub.

## Step 1: Train & Upload Model Weights to Hugging Face Hub
1. Open [train_colab.ipynb](train_colab.ipynb) in Google Colab (**Runtime -> Change runtime type -> T4 GPU**).
2. Run all cells to generate data, train for 5 epochs, run `model/evaluate.py`, and download `codet5_python_fixer_model.zip`.
3. Create a new **Model** repository on [huggingface.co/new](https://huggingface.co/new) (e.g. `<your-username>/codet5-python-error-fixer`).
4. Either:
   - Paste your HF write token and repo ID into the last cell of `train_colab.ipynb` and run it, **or**
   - Upload the contents of `model/saved_model/` and `model/tokenizer/` to the root of your HF model repo.
5. *(Optional for local runs)* Copy `model/eval_results.json` from Colab into `model/eval_results.json` locally and update the Results table in `README.md`.

## Step 2: Create a Hugging Face Space (Docker)
1. Go to [huggingface.co/new-space](https://huggingface.co/new-space).
2. Choose a Space name (e.g. `ai-code-error-finder`), select **Docker** as the SDK (**Blank** template), and **CPU basic (free)** hardware.
3. Push this repository to the Space's git remote (or connect your GitHub repo).

## Step 3: Set `MODEL_REPO` Environment Variable
1. In your Space, go to **Settings -> Variables and secrets**.
2. Add a **Variable**:
   - Name: `MODEL_REPO`
   - Value: `<your-username>/codet5-python-error-fixer`
3. Wait for the Docker build to finish (Space status turns **Running**).

## Step 4: Verify `/health` and `/fix`
1. Open `https://<your-space-subdomain>.hf.space/health` in your browser or run:
   ```bash
   curl https://<your-space-subdomain>.hf.space/health
   ```
   Confirm `"status": "ok"` and `"model_loaded": true`.
2. Test `/fix`:
   ```bash
   curl -X POST https://<your-space-subdomain>.hf.space/fix \
     -H "Content-Type: application/json" \
     -d '{"code": "for i in range(5)\n    pritn(i)"}'
   ```
3. Open `https://<your-space-subdomain>.hf.space/` and test all 3 example snippets in the UI.

## Step 5: Update `README.md`
Replace the Live Demo placeholder in `README.md` with your Space URL and add screenshots.

---

## Local Run Command
```bash
uvicorn backend.app:app --reload
```
Open `http://127.0.0.1:8000` (set `MODEL_REPO=<your-username>/codet5-python-error-fixer` if weights are not in `model/saved_model/`).

## Final Submission Checklist
- [ ] `pytest -v` passes all tests
- [ ] `train_colab.ipynb` run on GPU; `model/eval_results.json` recorded
- [ ] Weights uploaded to Hugging Face Hub (`MODEL_REPO`)
- [ ] Hugging Face Space Docker build running and `/health` returns `model_loaded: true`
- [ ] `README.md` updated with live Space URL, screenshots, and real evaluation numbers
- [ ] No model weights, tokens, or `.env` secrets committed to git
