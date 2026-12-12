import os

import torch
from transformers import AutoTokenizer, T5ForConditionalGeneration

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "saved_model")
TOKENIZER_DIR = os.path.join(BASE_DIR, "tokenizer")
MAX_INPUT_LEN = 256
MAX_OUTPUT_LEN = 256

_tokenizer = _model = _device = None


def _load():
    """Load the model on first use (not at import time) so the GUI starts quickly."""
    global _tokenizer, _model, _device
    if _model is not None:
        return
    if not (os.path.isdir(MODEL_DIR) and os.path.isdir(TOKENIZER_DIR)):
        raise FileNotFoundError(
            "Trained model not found. Run `python utils/generate_data.py` and "
            "`python model/train.py` first.")
    _device = "cuda" if torch.cuda.is_available() else "cpu"
    _tokenizer = AutoTokenizer.from_pretrained(TOKENIZER_DIR)
    _model = T5ForConditionalGeneration.from_pretrained(MODEL_DIR).to(_device)
    _model.eval()


def fix_code(code):
    _load()
    inputs = _tokenizer("fix: " + code, return_tensors="pt", truncation=True,
                        max_length=MAX_INPUT_LEN).to(_device)
    with torch.no_grad():
        out = _model.generate(**inputs, max_length=MAX_OUTPUT_LEN, num_beams=4,
                              early_stopping=True)
    return _tokenizer.decode(out[0], skip_special_tokens=True,
                             clean_up_tokenization_spaces=False)
