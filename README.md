# 🌿 GreenGaurd Ai — Plant Disease Detection System

**EfficientNetB3 + NVIDIA Triton + Google Gemini AI**
**GPU: NVIDIA GeForce GTX 1650 | Docker Hub: ashwath31**

---

## ⚡ OPEN IN VS CODE

Double-click `GreenGaurd Ai.code-workspace` → Opens everything perfectly organised.

---

## STEP-BY-STEP (follow in order)

### STEP 1 — Clone the base repo
```
git clone https://github.com/pkparthk/Plant-Disease-Detection.git
```
Copy ALL files from THIS folder INTO the cloned repo (overwrite when asked).

### STEP 2 — Add your Gemini API key
Open `backend/.env` → replace line:
```
GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE
```
Get free key at: https://aistudio.google.com/app/apikey

### STEP 3 — Backend setup
```
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
✅ Open: http://localhost:8000/docs

### STEP 4 — Frontend setup (new terminal)
```
cd frontend
npm install
npm run dev
```
✅ Open: http://localhost:5173

### STEP 5 — Download dataset
```
cd backend && venv\Scripts\activate && cd ..
python scripts/setup_kaggle.py
```
(~2.7 GB download — needs Kaggle account)

### STEP 6 — Train model
```
jupyter notebook PlantDiseaseDetection.ipynb
```
Run all cells. Takes 1-3 hours on GTX 1650.
Output: `backend/models/best_model.h5`

### STEP 7 — Export to ONNX
```
python scripts/export_to_onnx.py
```
Output: `model_repo/plant_disease/1/model.onnx`

### STEP 8 — Start all services
```
docker compose up --build -d
```
- Frontend:  http://localhost:3000
- Backend:   http://localhost:8000/docs
- Triton:    http://localhost:8001/v2/health/ready
- Prometheus: http://localhost:9090
- Grafana:   http://localhost:3001  (admin / plantguard123)

### STEP 9 — Test Triton
```
python scripts/test_triton.py
```

### STEP 10 — Push to Docker Hub
```
scripts\push_to_dockerhub.bat
```

---

## FOLDER STRUCTURE
```
GreenGaurd Ai/
├── GreenGaurd Ai.code-workspace   ← OPEN THIS IN VS CODE
├── docker-compose.yml          ← All 6 services
├── backend/
│   ├── .env                    ← Add GEMINI_API_KEY here
│   ├── requirements.txt
│   ├── Dockerfile
│   └── app/
│       ├── main.py             ← FastAPI entry point
│       ├── routers/predict.py  ← /predict /analyze /health
│       ├── adapters/triton_adapter.py  ← Triton GPU connection
│       └── services/
│           ├── llm_service.py  ← Gemini AI treatment reports
│           └── image_service.py ← Image preprocessing
├── frontend/
│   ├── Dockerfile
│   └── src/
│       ├── services/api.ts     ← React API client
│       └── components/TreatmentReport.tsx
├── model_repo/
│   └── plant_disease/
│       ├── config.pbtxt        ← Triton GPU config
│       └── 1/model.onnx        ← (created by export script)
├── monitoring/
│   ├── prometheus.yml
│   └── nginx.conf
└── scripts/
    ├── setup_kaggle.py         ← Download dataset
    ├── export_to_onnx.py       ← H5 → ONNX for Triton
    ├── test_triton.py          ← Verify Triton works
    └── push_to_dockerhub.bat   ← Push to ashwath31/
```
