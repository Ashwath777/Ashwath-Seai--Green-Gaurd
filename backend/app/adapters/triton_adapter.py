"""
Connects FastAPI to NVIDIA Triton Inference Server (GTX 1650 GPU).
"""
import os
import numpy as np
try:
    import tritonclient.http as httpclient
except ImportError:
    httpclient = None
from loguru import logger
from typing import Optional


class TritonAdapter:
    def __init__(self, triton_url="localhost:8000", model_name="plant_disease", model_version="1"):
        self.triton_url = triton_url
        self.model_name = model_name
        self.model_version = model_version
        self.client: Optional[httpclient.InferenceServerClient] = None
        self._connected = False

    def connect(self) -> bool:
        if httpclient is None:
            logger.warning("Triton client not installed. Skipping connection.")
            return False
        try:
            self.client = httpclient.InferenceServerClient(url=self.triton_url, verbose=False)
            if self.client.is_server_ready():
                logger.info(f"✅ Triton ready at {self.triton_url}")
                if self.client.is_model_ready(self.model_name):
                    logger.info(f"✅ Model '{self.model_name}' loaded on GPU")
                    self._connected = True
                    return True
            return False
        except Exception as e:
            logger.warning(f"Triton not available: {e}")
            self._connected = False
            return False

    @property
    def is_connected(self):
        return self._connected

    def predict(self, image_array: np.ndarray) -> dict:
        if not self._connected:
            raise RuntimeError("Not connected to Triton.")

        if image_array.ndim == 3:
            image_array = np.expand_dims(image_array, axis=0)
        image_array = image_array.astype(np.float32)

        inp = httpclient.InferInput("input", image_array.shape, "FP32")
        inp.set_data_from_numpy(image_array)
        out = httpclient.InferRequestedOutput("output", binary_data=True)

        response = self.client.infer(
            model_name=self.model_name,
            model_version=self.model_version,
            inputs=[inp],
            outputs=[out],
        )

        probs = response.as_numpy("output").flatten()
        class_idx = int(np.argmax(probs))
        confidence = float(probs[class_idx])
        return {"class_index": class_idx, "confidence": confidence, "probabilities": probs.tolist()}

    def health_check(self) -> dict:
        try:
            return {
                "triton_server": "ready" if self.client.is_server_ready() else "not_ready",
                "model": "ready" if self.client.is_model_ready(self.model_name) else "not_ready",
                "url": self.triton_url,
            }
        except Exception as e:
            return {"triton_server": "error", "error": str(e), "url": self.triton_url}


_triton_adapter: Optional[TritonAdapter] = None


def get_triton_adapter() -> TritonAdapter:
    global _triton_adapter
    if _triton_adapter is None:
        _triton_adapter = TritonAdapter(
            triton_url=os.getenv("TRITON_URL", "localhost:8000"),
            model_name=os.getenv("TRITON_MODEL_NAME", "plant_disease"),
            model_version=os.getenv("TRITON_MODEL_VERSION", "1"),
        )
    return _triton_adapter
