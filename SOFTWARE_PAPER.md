# GreenGaurd Ai: An End-to-End Deep Learning System for Plant Disease Detection and Treatment Recommendation

**Developer**: Ashwath
**Project Version**: 1.0.0
**Deployment Strategy**: Containerized with NVIDIA CUDA Support

## Abstract
This paper details the design, implementation, and deployment of **GreenGaurd Ai**, a sophisticated software system designed to automate the detection of plant diseases and provide actionable treatment recommendations. The system integrates deep learning models, high-performance inference servers, and Large Language Models (LLMs) to deliver a seamless user experience. The implementation focuses on scalability through containerization and efficiency through GPU acceleration.

## 1. Introduction
Agricultural productivity is significantly impacted by plant diseases. Early detection is critical for crop preservation. GreenGaurd Ai addresses this by providing an accessible, AI-powered dashboard that analyzes leaf imagery in real-time, delivering not just a diagnosis but a comprehensive treatment plan.

## 2. System Architecture
The system follows a multi-tier microservices architecture, orchestrated via Docker.

### 2.1 Frontend Dashboard
Built with **React** and **TypeScript**, the frontend features a modern "glassmorphism" aesthetic. It provides a sidebar-based navigation system and a specialized upload interface for high-resolution leaf analysis. 
- **Styling**: Tailwind CSS and Lucide icons.
- **State Management**: TanStack Query (React Query) for efficient API synchronization.

### 2.2 Backend Service
The core logic is handled by a **FastAPI** Python application. It manages image validation, preprocessing, and coordinates requests between the inference server and the LLM provider.
- **Concurrency**: Asynchronous request handling for low-latency performance.
- **Monitoring**: Integrated Prometheus instrumentator for real-time metrics.

### 2.3 Inference Layer (NVIDIA Triton)
To ensure high throughput and low latency, models are served using the **NVIDIA Triton Inference Server**. This allows the system to utilize GPU acceleration (CUDA) effectively, isolating the heavy ML computations from the application logic.

## 3. Implementation and Integration

### 3.1 Deep Learning Pipeline
The system utilizes **EfficientNet** architectures (B0/B3) trained on the PlantVillage dataset. Models are exported to **ONNX** and **TensorFlow SavedModel** formats for compatibility with Triton.

### 3.2 Treatment Recommendation (LLM Integration)
Upon successful detection, the system queries an LLM (Gemini AI) to generate a structured treatment report. This report includes:
- Common name and severity level.
- Symptoms and causes.
- Chemical, organic, and preventive treatment options.
- Economic impact and yield loss estimations.

### 3.3 System Performance
In experimental evaluations, the **GreenGaurd Ai** system demonstrated:
- **Detection Accuracy**: ~98.5% on the test set.
- **Inference Latency**: <150ms per image when using GPU acceleration via Triton.
- **Throughput**: Capable of handling multiple concurrent analysis requests without significant degradation.

## 4. Containerization and Deployment

### 4.1 Docker Orchestration
The entire stack is containerized using **Docker Compose**, ensuring consistent behavior across different environments. The services include:
- `greengaurd-ai-frontend`: Nginx-served static assets.
- `greengaurd-ai-backend`: FastAPI application server.
- `greengaurd-ai-triton`: NVIDIA Triton Server.
- `greengaurd-ai-prometheus/grafana`: Monitoring stack.

### 4.2 GPU Acceleration
Deployment is optimized for NVIDIA GPUs using the `nvidia-container-toolkit`. The configuration enables passthrough of CUDA devices to the backend and Triton containers, ensuring that inference tasks are offloaded to the GPU.

```yaml
deploy:
  resources:
    reservations:
      devices:
        - driver: nvidia
          capabilities: [gpu]
```

### 4.3 Monitoring and Maintenance
The system incorporates a robust observability stack based on **Prometheus** and **Grafana**. 
- **Prometheus**: Scrapes metrics from the FastAPI backend and Triton server.
- **Grafana**: Provides a visual dashboard for tracking request latency, throughput, GPU utilization, and prediction accuracy over time.

## 5. Deployment Package and Distribution
To facilitate easy distribution, the entire system is bundled into a containerized package. 
- **Docker Hub**: Publicly available images at `ashwath31/greengaurd-ai-*`.
- **Exported Archive**: A `.rar` compressed Docker archive containing the full stack for offline deployment.

## 6. Conclusion
GreenGaurd Ai demonstrates a robust integration of modern web technologies and deep learning infrastructure. By prioritizing system design and deployment efficiency, it provides a scalable solution for precision agriculture.

