import random
import time
import uuid
import requests

API_URL = "http://127.0.0.1:8000/score"


def make_event(force_fraud: bool = False) -> dict:
    if force_fraud:
        return {
            "transaction_id": f"txn_{uuid.uuid4().hex[:8]}",
            "amount": round(random.uniform(4500.0, 15000.0), 2),
            "hour": random.choice([1, 2, 3, 4]),
            "merchant_risk": round(random.uniform(0.75, 0.99), 2),
            "tx_velocity_1h": random.randint(8, 20),
            "foreign_flag": 1,
        }
    return {
        "transaction_id": f"txn_{uuid.uuid4().hex[:8]}",
        "amount": round(random.uniform(5.0, 160.0), 2),
        "hour": random.randint(8, 22),
        "merchant_risk": round(random.uniform(0.01, 0.25), 2),
        "tx_velocity_1h": random.randint(0, 4),
        "foreign_flag": 0 if random.random() < 0.95 else 1,
    }


def run_stream(events: int = 30, delay_sec: float = 0.3) -> None:
    for i in range(events):
        event = make_event(force_fraud=(i % 7 == 0))
        res = requests.post(API_URL, json=event, timeout=5)
        res.raise_for_status()
        data = res.json()
        print(
            f"[{i+1}/{events}] {data['transaction_id']} | "
            f"fraud={data['is_fraud']} | score={data['anomaly_score']} | "
            f"risk={data['risk_level']} | {data['latency_ms']}ms"
        )
        time.sleep(delay_sec)

    m = requests.get("http://127.0.0.1:8000/metrics", timeout=5).json()
    print("\nMetrics Summary:", m)


if __name__ == "__main__":
    run_stream()
