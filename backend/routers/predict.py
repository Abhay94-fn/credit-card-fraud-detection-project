"""
/predict - single transaction fraud prediction
"""
import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.schemas import TransactionInput, PredictionResponse, PredictionWithThreshold
from backend.models.db_models import Transaction
from backend.services.ml_service import predict_single
from backend.utils.logger import logger

router = APIRouter(prefix="/predict", tags=["Prediction"])


@router.post("", response_model=PredictionResponse)
@router.post("/", response_model=PredictionResponse)
def predict(body: PredictionWithThreshold, db: Session = Depends(get_db)):
    """
    Predict fraud for a single transaction.
    Accepts all 30 features as JSON. Returns fraud probability, risk score, label, etc.
    """
    try:
        features = body.model_dump(exclude={"custom_threshold"})
        result = predict_single(features, body.custom_threshold)

        # Save to DB
        txn = Transaction(
            input_features=json.dumps(features),
            fraud_probability=result["fraud_probability"],
            risk_score=result["risk_score"],
            prediction_label=result["prediction_label"],
            confidence=result["confidence"],
            reconstruction_error=result["reconstruction_error"],
            threshold_used=result["threshold_used"],
            amount=features.get("Amount"),
            is_flagged=result["prediction_label"] == "FRAUD",
            response_time_ms=result["response_time_ms"],
        )
        db.add(txn)
        db.commit()
        db.refresh(txn)

        result["transaction_id"] = txn.id
        logger.info(f"Prediction #{txn.id}: {result['prediction_label']} "
                     f"(risk={result['risk_score']:.1f}, "
                     f"time={result['response_time_ms']:.1f}ms)")
        return PredictionResponse(**result)
    except Exception as e:
        logger.error(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
