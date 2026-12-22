from contextlib import asynccontextmanager
from threading import Lock
import time
from fastapi import FastAPI
from app.model import load_model, train_and_save_model, transaction_to_vector
from app.schemas import ScoreResponse, Transaction

state = {
    "model": None,
    "total_scored": 0,
    "flagged_fraud": 0,
    "latencies_ms": [],
}
lock = Lock()


@asynccontextmanager
async def lifespan(app: FastAPI):
    state["model"] = load_model()
    yield


app = FastAPI(title="Real-Time Fraud Detector", version="1.0.0", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": state["model"] is not None}


@app.post("/retrain")
def retrain():
    path = train_and_save_model()
    with lock:
        state["model"] = load_model()
    return {"status": "retrained", "artifact": str(path)}


@app.post("/score", response_model=ScoreResponse)
def score_transaction(tx: Transaction):
    start = time.perf_counter()
    vec = transaction_to_vector(tx.model_dump())

    with lock:
        model = state["model"]
        # decision_function: negative values indicate anomalies
        raw_score = float(model.decision_function(vec)[0])
        pred = int(model.predict(vec)[0])  # -1 = anomaly, 1 = normal
        is_fraud = pred == -1
        risk_score = round(max(0.0, min(1.0, 0.5 - raw_score)), 4)

        latency_ms = round((time.perf_counter() - start) * 1000, 2)
        state["total_scored"] += 1
        if is_fraud:
            state["flagged_fraud"] += 1
        state["latencies_ms"].append(latency_ms)
        if len(state["latencies_ms"]) > 1000:
            state["latencies_ms"].pop(0)

    risk_level = "HIGH" if risk_score >= 0.7 else "MEDIUM" if is_fraud else "LOW"
    return ScoreResponse(
        transaction_id=tx.transaction_id,
        anomaly_score=risk_score,
        is_fraud=is_fraud,
        risk_level=risk_level,
        latency_ms=latency_ms,
    )


@app.get("/metrics")
def metrics():
    with lock:
        lats = sorted(state["latencies_ms"])
        p95 = lats[int(0.95 * (len(lats) - 1))] if lats else 0.0
        total = state["total_scored"]
        flagged = state["flagged_fraud"]
    return {
        "total_scored": total,
        "flagged_fraud": flagged,
        "fraud_rate": round(flagged / total, 4) if total else 0.0,
        "p95_latency_ms": p95,
    }
