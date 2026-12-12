"""Fine-tune CodeT5-small to fix buggy Python code.

Run from the project root:  python model/train.py --epochs 5
"""
import argparse
import json
import os

import torch
from datasets import load_dataset
from torch.utils.data import DataLoader
from transformers import AutoTokenizer, DataCollatorForSeq2Seq, T5ForConditionalGeneration

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
MODEL_DIR = os.path.join(ROOT, "model", "saved_model")
TOKENIZER_DIR = os.path.join(ROOT, "model", "tokenizer")
LOG_PATH = os.path.join(ROOT, "model", "training_log.json")

BASE_MODEL = "Salesforce/codet5-small"
MAX_LEN = 256


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=5)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--lr", type=float, default=5e-5)
    args = ap.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("Device:", device)

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
    model = T5ForConditionalGeneration.from_pretrained(BASE_MODEL).to(device)

    data = load_dataset("json", data_files={
        "train": os.path.join(DATA_DIR, "train.json"),
        "validation": os.path.join(DATA_DIR, "val.json"),
    })

    def preprocess(ex):
        enc = tokenizer("fix: " + ex["input"], truncation=True, max_length=MAX_LEN)
        enc["labels"] = tokenizer(ex["output"], truncation=True, max_length=MAX_LEN)["input_ids"]
        return enc

    data = data.map(preprocess, remove_columns=data["train"].column_names)

    # Pads each batch dynamically and masks label padding with -100 so it is ignored by the loss.
    collator = DataCollatorForSeq2Seq(tokenizer, model=model, label_pad_token_id=-100)
    train_loader = DataLoader(data["train"], batch_size=args.batch_size, shuffle=True,
                              collate_fn=collator)
    val_loader = DataLoader(data["validation"], batch_size=args.batch_size, collate_fn=collator)

    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr)
    log, best_val = [], float("inf")

    for epoch in range(1, args.epochs + 1):
        model.train()
        total = 0.0
        for step, batch in enumerate(train_loader, 1):
            batch = {k: v.to(device) for k, v in batch.items()}
            optimizer.zero_grad()
            loss = model(**batch).loss
            loss.backward()
            optimizer.step()
            total += loss.item()
            if step % 50 == 0:
                print(f"epoch {epoch} step {step}/{len(train_loader)} loss {loss.item():.4f}")
        train_loss = total / len(train_loader)

        model.eval()
        val_total = 0.0
        with torch.no_grad():
            for batch in val_loader:
                batch = {k: v.to(device) for k, v in batch.items()}
                val_total += model(**batch).loss.item()
        val_loss = val_total / len(val_loader)

        print(f"Epoch {epoch}: train_loss={train_loss:.4f} val_loss={val_loss:.4f}")
        log.append({"epoch": epoch, "train_loss": train_loss, "val_loss": val_loss})

        if val_loss < best_val:  # keep only the best checkpoint
            best_val = val_loss
            model.save_pretrained(MODEL_DIR)
            tokenizer.save_pretrained(TOKENIZER_DIR)
            print("  saved best model")

    with open(LOG_PATH, "w") as f:
        json.dump(log, f, indent=2)
    print("Training complete. Best val loss:", round(best_val, 4))


if __name__ == "__main__":
    main()
