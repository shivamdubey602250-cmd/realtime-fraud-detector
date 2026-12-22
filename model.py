from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import IsolationForest

ARTIFACT_DIR = Path("artifacts")
MODEL_PATH = ARTIFACT_DIR / "model.joblib"

FEATURES = [
    "amount",
    "hour",
    "merchant_risk",
    "tx_velocity_1h",
    "foreign_flag",
]


def generate_training_data(n_samples: int = 5000, seed: int = 42) -> np.ndarray:
    rng = np.random.default_rng(seed)
    amount = rng.lognormal(mean=3.6, sigma=0.7, size=n_samples)
    hour = rng.integers(7, 23, size=n_samples)
    merchant_risk = rng.beta(1.5, 8.0, size=n_samples)
    tx_velocity_1h = rng.poisson(lam=2.0, size=n_samples)
    foreign_flag = rng.binomial(1, 0.05, size=n_samples)
    return np.column_stack([amount, hour, merchant_risk, tx_velocity_1h, foreign_flag])


def train_and_save_model() -> Path:
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    X_train = generate_training_data()
    model = IsolationForest(
        n_estimators=150,
        contamination=0.03,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train)
    joblib.dump(model, MODEL_PATH)
    return MODEL_PATH


def load_model() -> IsolationForest:
    if not MODEL_PATH.exists():
        return joblib.load(train_and_save_model())
    return joblib.load(MODEL_PATH)


def transaction_to_vector(tx: dict) -> np.ndarray:
    return np.array([[tx[col] for col in FEATURES]], dtype=float)
