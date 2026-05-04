#!/bin/bash
set -e

echo "🚀 Starting Training Pipeline..."

# Ensure output directories exist
mkdir -p backend/models
mkdir -p model_repo/plant_disease/1

echo "📓 Executing Training Script: train_script.py"
python3 train_script.py

echo "🔄 Converting Model to ONNX using official script..."
python3 scripts/export_to_onnx.py

echo "🎉 Training Pipeline Completed Successfully!"
