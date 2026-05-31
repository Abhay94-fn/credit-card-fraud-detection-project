"""
/analytics - dashboard statistics and chart data
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.database import get_db
from backend.models.schemas import DashboardSummary
from backend.models.db_models import Transaction
from backend.services.ml_service import get_config

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(db: Session = Depends(get_db)):
    """Get overall dashboard statistics."""
    total = db.query(Transaction).count()
    fraud = db.query(Transaction).filter(Transaction.prediction_label == "FRAUD").count()
    genuine = total - fraud
    avg_risk = db.query(func.avg(Transaction.risk_score)).scalar() or 0
    avg_time = db.query(func.avg(Transaction.response_time_ms)).scalar() or 0
    high_risk = db.query(Transaction).filter(Transaction.risk_score > 70).count()
    return DashboardSummary(
        total_transactions=total,
        total_fraud=fraud,
        total_genuine=genuine,
        fraud_rate=round(fraud / total, 4) if total > 0 else 0,
        avg_risk_score=round(avg_risk, 2),
        avg_response_time=round(avg_time, 2),
        high_risk_count=high_risk,
    )


@router.get("/timeline")
def timeline_data(db: Session = Depends(get_db)):
    """Get recent predictions grouped for timeline charts."""
    txns = (db.query(Transaction)
              .order_by(Transaction.timestamp.desc())
              .limit(100)
              .all())
    data = []
    for t in reversed(txns):
        data.append({
            "id": t.id,
            "timestamp": t.timestamp.isoformat() if t.timestamp else None,
            "risk_score": t.risk_score,
            "label": t.prediction_label,
            "amount": t.amount,
            "reconstruction_error": t.reconstruction_error,
        })
    return data


@router.get("/model-info")
def model_info():
    """Return model configuration and evaluation metrics."""
    config = get_config()
    return {
        "encoding_dim": config.get("encoding_dim"),
        "epochs": config.get("epochs"),
        "batch_size": config.get("batch_size"),
        "threshold": config.get("threshold"),
        "roc_auc": config.get("roc_auc"),
        "avg_precision": config.get("avg_precision"),
        "normal_mse_mean": config.get("normal_mse_mean"),
        "normal_mse_std": config.get("normal_mse_std"),
        "fraud_mse_mean": config.get("fraud_mse_mean"),
        "fraud_mse_std": config.get("fraud_mse_std"),
        "confusion_matrix": config.get("confusion_matrix"),
        "roc_curve": config.get("roc_curve"),
        "feature_names": config.get("feature_names"),
    }


@router.get("/distribution")
def risk_distribution(db: Session = Depends(get_db)):
    """Get risk score distribution for histogram."""
    txns = db.query(Transaction.risk_score).all()
    scores = [t.risk_score for t in txns]
    # Bin into 10 buckets
    buckets = [0] * 10
    for s in scores:
        idx = min(int(s // 10), 9)
        buckets[idx] += 1
    return {
        "labels": [f"{i*10}-{(i+1)*10}" for i in range(10)],
        "values": buckets,
    }
