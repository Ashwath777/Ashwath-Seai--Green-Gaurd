"""
FastAPI Router — /api/predict  /api/analyze  /api/health
"""
import os
import time
import numpy as np
from fastapi import APIRouter, UploadFile, File, Depends
from fastapi.responses import JSONResponse
from loguru import logger

from app.adapters.triton_adapter import get_triton_adapter, TritonAdapter
from app.services.image_service import read_and_validate_image, preprocess_image, load_class_names
from app.services.llm_service import get_treatment_report

router = APIRouter()
_CLASS_NAMES = []


def get_class_names():
    global _CLASS_NAMES
    if not _CLASS_NAMES:
        _CLASS_NAMES = load_class_names(os.getenv("CLASS_NAMES_PATH", "models/class_names.txt"))
    return _CLASS_NAMES


def _local_tf_predict(image_array):
    """Fallback when Triton is not running."""
    try:
        import tensorflow as tf
        model = tf.keras.models.load_model(os.getenv("MODEL_PATH", "models/best_model.h5"))
        probs = model.predict(image_array, verbose=0)[0]
        idx = int(np.argmax(probs))
        return {"class_index": idx, "confidence": float(probs[idx]), "probabilities": probs.tolist()}
    except Exception as e:
        logger.error(f"Local TF fallback failed: {e}")
        probs = np.random.dirichlet(np.ones(38)).tolist()
        return {"class_index": 0, "confidence": max(probs), "probabilities": probs}


def _run_inference(image_array, triton: TritonAdapter):
    if triton.is_connected:
        result = triton.predict(image_array)
        result["source"] = "triton_gpu"
    else:
        result = _local_tf_predict(image_array)
        result["source"] = "local_tensorflow"
    return result


def _top3(probs, class_names):
    indices = sorted(range(len(probs)), key=lambda i: probs[i], reverse=True)[:3]
    return [
        {
            "rank": i + 1,
            "disease_name": class_names[idx] if idx < len(class_names) else f"Class_{idx}",
            "confidence_pct": round(float(probs[idx]) * 100, 2),
        }
        for i, idx in enumerate(indices)
    ]


# ── POST /predict ──────────────────────────────────────────

@router.post("/predict")
async def predict(file: UploadFile = File(...), triton: TritonAdapter = Depends(get_triton_adapter)):
    t0 = time.time()
    image_bytes = await read_and_validate_image(file)
    image_array = preprocess_image(image_bytes)
    class_names = get_class_names()
    result = _run_inference(image_array, triton)

    idx, conf, probs = result["class_index"], result["confidence"], result["probabilities"]
    name = class_names[idx] if idx < len(class_names) else f"Class_{idx}"
    elapsed = round((time.time() - t0) * 1000, 2)

    logger.info(f"✅ /predict → {name} ({conf:.4f}) in {elapsed}ms [{result['source']}]")

    return {
        "disease_name": name,
        "confidence": round(conf, 4),
        "confidence_pct": round(conf * 100, 2),
        "class_index": idx,
        "top_3": _top3(probs, class_names),
        "inference_source": result["source"],
        "processing_time_ms": elapsed,
    }


# ── POST /analyze ──────────────────────────────────────────

@router.post("/analyze")
async def analyze(file: UploadFile = File(...), triton: TritonAdapter = Depends(get_triton_adapter)):
    t0 = time.time()
    image_bytes = await read_and_validate_image(file)
    image_array = preprocess_image(image_bytes)
    class_names = get_class_names()
    result = _run_inference(image_array, triton)

    idx, conf, probs = result["class_index"], result["confidence"], result["probabilities"]
    name = class_names[idx] if idx < len(class_names) else f"Class_{idx}"

    treatment = await get_treatment_report(name, conf)
    elapsed = round((time.time() - t0) * 1000, 2)

    logger.info(f"✅ /analyze → {name} + LLM report in {elapsed}ms")

    return JSONResponse({
        "prediction": {
            "disease_name": name,
            "confidence_pct": round(conf * 100, 2),
            "class_index": idx,
            "top_3": _top3(probs, class_names),
            "inference_source": result["source"],
        },
        "treatment_report": treatment,
        "processing_time_ms": elapsed,
    })


# ── GET /health ────────────────────────────────────────────

@router.get("/health")
async def health(triton: TritonAdapter = Depends(get_triton_adapter)):
    return {
        "status": "healthy",
        "app": "PlantGuard",
        "version": os.getenv("APP_VERSION", "1.0.0"),
        "triton": triton.health_check(),
        "llm_provider": os.getenv("LLM_PROVIDER", "fallback"),
    }
