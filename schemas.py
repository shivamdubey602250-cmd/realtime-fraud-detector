from pydantic import BaseModel, Field


class Transaction(BaseModel):
    transaction_id: str = Field(..., examples=["txn_1001"])
    amount: float = Field(..., ge=0)
    hour: int = Field(..., ge=0, le=23)
    merchant_risk: float = Field(..., ge=0.0, le=1.0)
    tx_velocity_1h: int = Field(..., ge=0)
    foreign_flag: int = Field(..., ge=0, le=1)


class ScoreResponse(BaseModel):
    transaction_id: str
    anomaly_score: float
    is_fraud: bool
    risk_level: str
    latency_ms: float
