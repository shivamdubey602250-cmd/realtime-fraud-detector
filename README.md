# Real-Time Fraud / Anomaly Detector

Real-time transaction scoring service built with **FastAPI**, **Scikit-learn (`IsolationForest`)**, and a live event simulator.
## Live Demo
- **API Base:** https://realtime-fraud-detector-vkih.onrender.com
- **Swagger UI (`/docs`):** https://realtime-fraud-detector-vkih.onrender.com/docs
- **Metrics (`/metrics`):** https://realtime-fraud-detector-vkih.onrender.com/metrics
- **Health (`/health`):** https://realtime-fraud-detector-vkih.onrender.com/health
- 
## Quick Start (Local)
```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Run the simulator in a second terminal:
```bash
python simulator/stream.py
```

## Run with Docker
```bash
docker build -t fraud-detector .
docker run -p 8000:8000 fraud-detector
```

## API Endpoints
- `GET /health` — Service & model status
- `POST /score` — Score a single transaction in real time
- `GET /metrics` — Total scored, fraud rate, and p95 latency
- `POST /retrain` — Retrain and reload the IsolationForest model

## Resume Bullet Ideas
- Built a low-latency FastAPI fraud-scoring microservice using `IsolationForest` with `/score`, `/metrics`, and `/retrain` endpoints.
- Implemented a real-time event simulator generating normal and anomalous bursts to validate p95 latency and fraud flag rates.
- Containerized the inference pipeline with Docker for reproducible local and cloud deployments.
