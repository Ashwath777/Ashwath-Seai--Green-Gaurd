import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

from app.routers.predict import router as predict_router
from app.adapters.triton_adapter import get_triton_adapter


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🌱 GreenGaurd Ai starting up...")
    triton = get_triton_adapter()
    if triton.connect():
        logger.info("✅ Triton Inference Server connected (GPU mode)")
    else:
        logger.warning("⚠️  Triton not available — using local TF fallback")
    yield
    logger.info("🌱 GreenGaurd Ai shutting down...")


app = FastAPI(
    title="GreenGaurd Ai — Plant Disease Detection API",
    description="EfficientNetB3 + NVIDIA Triton + Gemini AI | GTX 1650 CUDA",
    version=os.getenv("APP_VERSION", "1.0.0"),
    lifespan=lifespan,
)

CORS_ORIGINS = os.getenv(
    "CORS_ORIGINS",
    "http://localhost:5173,http://localhost:3000",
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)

try:
    from prometheus_fastapi_instrumentator import Instrumentator
    Instrumentator().instrument(app).expose(app)
    logger.info("✅ Prometheus metrics at /metrics")
except ImportError:
    pass

app.include_router(predict_router, prefix="/api", tags=["Prediction"])


@app.get("/", tags=["Root"])
async def root():
    return {
        "app": "GreenGaurd Ai",
        "version": os.getenv("APP_VERSION", "1.0.0"),
        "docs": "/docs",
        "health": "/api/health",
        "predict": "/api/predict",
        "analyze": "/api/analyze",
    }
