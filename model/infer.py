from transformers import AutoTokenizer, T5ForConditionalGeneration
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

tokenizer_path = os.path.join(BASE_DIR, "tokenizer")
model_path = os.path.join(BASE_DIR, "saved_model")

tokenizer = AutoTokenizer.from_pretrained(tokenizer_path)
model = T5ForConditionalGeneration.from_pretrained(model_path)

def fix_code(code):
    inputs = tokenizer("fix: " + code, return_tensors="pt")
    outputs = model.generate(**inputs, max_length=128)
    return tokenizer.decode(outputs[0], skip_special_tokens=True)