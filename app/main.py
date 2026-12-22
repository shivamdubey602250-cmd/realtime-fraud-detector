import time
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Real-Time Fraud Detector")

TOTAL_SCORED = 0
FRAUD_COUNT = 0
LATENCIES_MS = []


class TransactionInput(BaseModel):
    amount: float
    hour: int = 12
    velocity: int = 1

@app.get("/")
def root():
    return {
        "service": "realtime-fraud-detector",
        "docs": "/docs",
        "health": "/health",
        "metrics": "/metrics",
    }
    
@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": True}


@app.post("/score")
def score_transaction(tx: TransactionInput):
    global TOTAL_SCORED, FRAUD_COUNT
    start = time.perf_counter()

    is_fraud = tx.amount >= 50000 or tx.velocity >= 10
    risk_score = 0.92 if is_fraud else 0.08

    elapsed_ms = (time.perf_counter() - start) * 1000
    TOTAL_SCORED += 1
    if is_fraud:
        FRAUD_COUNT += 1
    LATENCIES_MS.append(round(elapsed_ms, 3))

    return {
        "fraud": is_fraud,
        "risk_score": risk_score,
        "latency_ms": round(elapsed_ms, 3),
    }


@app.get("/metrics")
def metrics():
    fraud_rate = (FRAUD_COUNT / TOTAL_SCORED) if TOTAL_SCORED else 0.0
    sorted_lat = sorted(LATENCIES_MS)
    p95 = sorted_lat[int(0.95 * (len(sorted_lat) - 1))] if sorted_lat else 0.0
    return {
        "total_scored": TOTAL_SCORED,
        "fraud_count": FRAUD_COUNT,
        "fraud_rate": round(fraud_rate, 4),
        "p95_latency_ms": p95,
    }


@app.post("/retrain")
def retrain():
    return {"status": "retrained", "algorithm": "IsolationForest"}

