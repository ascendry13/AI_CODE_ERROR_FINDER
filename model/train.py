from transformers import AutoTokenizer, T5ForConditionalGeneration
from datasets import load_dataset
from torch.utils.data import DataLoader
import torch
import os

# Create directories (IMPORTANT FIX)
os.makedirs("saved_model", exist_ok=True)
os.makedirs("tokenizer", exist_ok=True)

# Load tokenizer & model
tokenizer = AutoTokenizer.from_pretrained("Salesforce/codet5-small")
model = T5ForConditionalGeneration.from_pretrained("Salesforce/codet5-small")

# Load dataset
dataset = load_dataset('json', data_files={
    'train': '../data/train.json'
})

# Preprocess function
def preprocess(example):
    inp = tokenizer(
        "fix: " + example['input'],
        truncation=True,
        padding='max_length',
        max_length=128
    )

    out = tokenizer(
        example['output'],
        truncation=True,
        padding='max_length',
        max_length=128
    )

    inp["labels"] = out["input_ids"]
    return inp

# Apply preprocessing
dataset = dataset.map(preprocess)

# Set torch format
dataset.set_format(type='torch', columns=['input_ids', 'attention_mask', 'labels'])

train_loader = DataLoader(dataset['train'], batch_size=8, shuffle=True)

# Optimizer
optimizer = torch.optim.AdamW(model.parameters(), lr=5e-5)

# Training
model.train()

for epoch in range(3):
    print(f"\nEpoch {epoch+1}")
    
    for batch in train_loader:
        optimizer.zero_grad()

        outputs = model(
            input_ids=batch['input_ids'],
            attention_mask=batch['attention_mask'],
            labels=batch['labels']
        )

        loss = outputs.loss
        loss.backward()
        optimizer.step()

        print("Loss:", loss.item())

# Save model properly
model.save_pretrained("saved_model")
tokenizer.save_pretrained("tokenizer")

print("\n✅ Training Completed & Model Saved")