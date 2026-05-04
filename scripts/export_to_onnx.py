"""
Export trained model to ONNX for Triton.
Run AFTER training:  python scripts/export_to_onnx.py
"""
import os, sys, shutil, numpy as np

print("="*50)
print("  PlantGuard — Export H5 → ONNX")
print("="*50)

H5   = "backend/models/best_model.h5"
ONNX_BACK   = "backend/models/plant_model.onnx"
ONNX_TRITON = "model_repo/plant_disease/1/model.onnx"

if not os.path.exists(H5):
    print(f"\n❌ Not found: {H5}")
    print("   Train model first using PlantDiseaseDetection.ipynb")
    sys.exit(1)

print(f"\n✅ Model found: {H5} ({os.path.getsize(H5)/1e6:.1f} MB)")

import tensorflow as tf
print(f"   GPU: {tf.config.list_physical_devices('GPU')}")
model = tf.keras.models.load_model(H5)
print(f"   Input : {model.input_shape}")
print(f"   Output: {model.output_shape}")

print("\n🔄 Converting to ONNX...")
import tf2onnx, onnx
spec = (tf.TensorSpec((None, 224, 224, 3), tf.float32, name="input"),)
tf2onnx.convert.from_keras(model, input_signature=spec, opset=17, output_path=ONNX_BACK)
print(f"   ✅ Saved: {ONNX_BACK} ({os.path.getsize(ONNX_BACK)/1e6:.1f} MB)")

onnx.checker.check_model(onnx.load(ONNX_BACK))
print("   ✅ ONNX validation passed")

os.makedirs(os.path.dirname(ONNX_TRITON), exist_ok=True)
shutil.copy2(ONNX_BACK, ONNX_TRITON)
print(f"   ✅ Copied to Triton: {ONNX_TRITON}")

print("\n🚀 Testing with ONNX Runtime...")
import onnxruntime as ort
sess = ort.InferenceSession(ONNX_TRITON, providers=["CUDAExecutionProvider","CPUExecutionProvider"])
dummy = np.random.randn(1, 224, 224, 3).astype(np.float32)
out = sess.run(None, {sess.get_inputs()[0].name: dummy})
print(f"   Provider: {sess.get_providers()[0]}")
print(f"   Output  : {out[0].shape}")

print("\n" + "="*50)
print("  EXPORT COMPLETE ✅")
print("  Next: docker compose up triton")
print("  Then: python scripts/test_triton.py")
print("="*50)
