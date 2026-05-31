"""
Pydantic schemas for request / response validation
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# ── Prediction ───────────────────────────────────────────────────────
class TransactionInput(BaseModel):
    """A single transaction – 30 features (V1-V28 + Time + Amount)."""
    Time: float = Field(..., description="Seconds elapsed since first transaction")
    V1: float = 0; V2: float = 0; V3: float = 0; V4: float = 0
    V5: float = 0; V6: float = 0; V7: float = 0; V8: float = 0
    V9: float = 0; V10: float = 0; V11: float = 0; V12: float = 0
    V13: float = 0; V14: float = 0; V15: float = 0; V16: float = 0
    V17: float = 0; V18: float = 0; V19: float = 0; V20: float = 0
    V21: float = 0; V22: float = 0; V23: float = 0; V24: float = 0
    V25: float = 0; V26: float = 0; V27: float = 0; V28: float = 0
    Amount: float = Field(..., ge=0, description="Transaction amount")

    class Config:
        json_schema_extra = {
            "example": {
                "Time": 406.0, "V1": -1.36, "V2": -0.07, "V3": 2.54, "V4": 1.38,
                "V5": -0.34, "V6": 0.46, "V7": 0.24, "V8": 0.10, "V9": 0.36,
                "V10": 0.09, "V11": -0.55, "V12": -0.62, "V13": -0.99, "V14": -0.31,
                "V15": 1.47, "V16": -0.47, "V17": 0.21, "V18": 0.03, "V19": 0.40,
                "V20": 0.25, "V21": -0.02, "V22": 0.28, "V23": -0.11, "V24": -0.34,
                "V25": -0.72, "V26": -0.33, "V27": -0.14, "V28": -0.06, "Amount": 149.62,
            }
        }


class PredictionResponse(BaseModel):
    fraud_probability: float = Field(..., description="Probability 0-1")
    risk_score: float = Field(..., description="Risk score 0-100")
    prediction_label: str = Field(..., description="FRAUD or GENUINE")
    confidence: float = Field(..., description="Confidence percentage")
    reconstruction_error: float = Field(..., description="Autoencoder MSE")
    threshold_used: float
    response_time_ms: float
    transaction_id: int
    explanation: List[str] = Field(default_factory=list, description="Why flagged")


class PredictionWithThreshold(TransactionInput):
    """Prediction request with optional custom threshold."""
    custom_threshold: Optional[float] = None


# ── Auth ─────────────────────────────────────────────────────────────
class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── History ──────────────────────────────────────────────────────────
class TransactionRecord(BaseModel):
    id: int
    timestamp: datetime
    fraud_probability: float
    risk_score: float
    prediction_label: str
    confidence: float
    reconstruction_error: float
    amount: Optional[float]
    is_flagged: bool
    response_time_ms: Optional[float]
    batch_id: Optional[str]

    class Config:
        from_attributes = True


class HistoryResponse(BaseModel):
    total: int
    page: int
    per_page: int
    transactions: List[TransactionRecord]


# ── Analytics ────────────────────────────────────────────────────────
class DashboardSummary(BaseModel):
    total_transactions: int
    total_fraud: int
    total_genuine: int
    fraud_rate: float
    avg_risk_score: float
    avg_response_time: float
    high_risk_count: int  # risk > 70


class BatchUploadResponse(BaseModel):
    batch_id: str
    total_processed: int
    fraud_count: int
    genuine_count: int
    results: List[PredictionResponse]
