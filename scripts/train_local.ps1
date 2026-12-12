# Fallback CPU training script (3 epochs on a smaller 1000-sample dataset)
# Run from the repository root: .\scripts\train_local.ps1

$ErrorActionPreference = "Stop"

Write-Host "Generating 1000 synthetic training samples..."
python utils/generate_data.py --n 1000

Write-Host "Training CodeT5-small for 3 epochs on CPU (this may take a while)..."
python model/train.py --epochs 3 --batch-size 8

Write-Host "Running evaluation..."
python model/evaluate.py
