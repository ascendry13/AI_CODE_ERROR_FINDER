# Project Report Outline

1. **Title Page & Abstract**
   - Project title, author, date, and 150-word abstract summarizing CodeT5-small fine-tuning for Python syntax repair.
2. **Introduction**
   - Motivation, problem statement, scope (Python-only, synthetic syntax & typo repair), and objectives.
3. **Literature / Tooling Survey**
   - Rule-based linters vs. neural program repair; why `Salesforce/codet5-small` (encoder-decoder transformer pre-trained on code).
4. **System Architecture**
   - End-to-end pipeline diagram (Data -> Training -> Inference + AST Verification -> FastAPI -> Web UI / Tkinter).
5. **Dataset Design**
   - Synthetic template & mutation design (`utils/generate_data.py`), deduplication (`utils/preprocessor.py`), 80/10/10 split.
6. **Model Fine-Tuning & Inference**
   - Tokenization (`fix: ` prefix), dynamic padding with `DataCollatorForSeq2Seq`, `-100` label masking, beam search (`num_beams=4`), `ast.parse` verification.
7. **Web Application & Deployment**
   - FastAPI endpoints (`/health`, `/fix`), validation & timeout handling, responsive dark-theme frontend, Dockerized Hugging Face Space deployment.
8. **Testing & Evaluation**
   - Automated `pytest` suite (`tests/`), GitHub Actions CI, and `model/evaluate.py` metrics (Exact Match, Valid Python %).
9. **Limitations & Future Work**
   - Synthetic-only scope, 256-token window, future real-world datasets and IDE integration.
10. **Conclusion & References**
