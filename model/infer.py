"""Inference wrapper for fine-tuned CodeT5-small Python code repair."""

import os

import torch
from transformers import AutoTokenizer, T5ForConditionalGeneration

from core.analysis import changed_lines, detect_error, explain_changes, is_valid_python

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "saved_model")
TOKENIZER_DIR = os.path.join(BASE_DIR, "tokenizer")
MAX_INPUT_LEN = 256
MAX_OUTPUT_LEN = 256

_WEIGHT_FILES = (
    "model.safetensors",
    "pytorch_model.bin",
    "tf_model.h5",
    "flax_model.msgpack",
)

_tokenizer = None
_model = None
_device = None


def _has_local_weights() -> bool:
    if not (os.path.isdir(MODEL_DIR) and os.path.isdir(TOKENIZER_DIR)):
        return False
    return any(os.path.isfile(os.path.join(MODEL_DIR, fname)) for fname in _WEIGHT_FILES)


def load_model() -> None:
    """Load the model once from local weights or Hugging Face Hub (`MODEL_REPO`)."""
    global _tokenizer, _model, _device
    if _model is not None and _tokenizer is not None:
        return

    _device = "cuda" if torch.cuda.is_available() else "cpu"

    if _has_local_weights():
        _tokenizer = AutoTokenizer.from_pretrained(TOKENIZER_DIR)
        _model = T5ForConditionalGeneration.from_pretrained(MODEL_DIR).to(_device)
        _model.eval()
        return

    model_repo = os.environ.get("MODEL_REPO", "").strip()
    if model_repo:
        try:
            _tokenizer = AutoTokenizer.from_pretrained(model_repo)
            _model = T5ForConditionalGeneration.from_pretrained(model_repo).to(_device)
        except OSError:
            _tokenizer = AutoTokenizer.from_pretrained(model_repo, subfolder="tokenizer")
            _model = T5ForConditionalGeneration.from_pretrained(
                model_repo, subfolder="saved_model"
            ).to(_device)
        _model.eval()
        return

    raise FileNotFoundError(
        "Trained model weights not found locally in 'model/saved_model' and "
        "MODEL_REPO environment variable is not set. Train the model with "
        "`train_colab.ipynb` (or `python model/train.py`) or set MODEL_REPO to "
        "a Hugging Face Hub repository id."
    )


def _generate_fix(code: str) -> str:
    """Run sequence-to-sequence generation on a single code snippet."""
    load_model()
    inputs = _tokenizer(
        "fix: " + code,
        return_tensors="pt",
        truncation=True,
        max_length=MAX_INPUT_LEN,
    ).to(_device)
    with torch.no_grad():
        out = _model.generate(
            **inputs,
            max_length=MAX_OUTPUT_LEN,
            num_beams=4,
            early_stopping=True,
        )
    return _tokenizer.decode(
        out[0],
        skip_special_tokens=True,
        clean_up_tokenization_spaces=False,
    )


def fix_code(code: str) -> dict:
    """Fix buggy Python code and return structured analysis and explanation."""
    if not isinstance(code, str) or not code.strip():
        raise ValueError("Input code must be a non-empty string.")

    syntax_error = detect_error(code)
    fixed = _generate_fix(code)

    return {
        "fixed_code": fixed,
        "changed_lines": changed_lines(code, fixed),
        "is_valid_python": is_valid_python(fixed),
        "explanation": explain_changes(code, fixed, syntax_error=syntax_error),
    }
