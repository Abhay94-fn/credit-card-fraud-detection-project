"""
/batch - CSV batch upload for fraud detection
"""
import csv
import io
import uuid
import json
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.schemas import BatchUploadResponse, PredictionResponse
from backend.models.db_models import Transaction
from backend.services.ml_service import predict_single
from backend.utils.logger import logger

router = APIRouter(prefix="/batch", tags=["Batch Processing"])


@router.post("/upload", response_model=BatchUploadResponse)
async def batch_upload(
    file: UploadFile = File(..., description="CSV file with transaction data"),
    db: Session = Depends(get_db),
):
    """
    Upload a CSV file for batch fraud detection.
    CSV must have columns matching the 30 transaction features.
    """
    if not file.filename.endswith(".csv"):
        raise HTTPException(400, "Only CSV files are accepted")

    try:
        content = await file.read()
        text = content.decode("utf-8")
        reader = csv.DictReader(io.StringIO(text))

        batch_id = str(uuid.uuid4())[:8]
        results = []
        fraud_count = 0
        genuine_count = 0

        for row in reader:
            # Convert string values to float
            features = {}
            for key, val in row.items():
                if key.strip() == "Class":
                    continue  # skip label column if present
                try:
                    features[key.strip()] = float(val)
                except (ValueError, TypeError):
                    features[key.strip()] = 0.0

            result = predict_single(features)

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
                batch_id=batch_id,
            )
            db.add(txn)
            db.flush()

            result["transaction_id"] = txn.id
            results.append(PredictionResponse(**result))

            if result["prediction_label"] == "FRAUD":
                fraud_count += 1
            else:
                genuine_count += 1

        db.commit()
        logger.info(f"Batch {batch_id}: {len(results)} processed, {fraud_count} fraud")

        return BatchUploadResponse(
            batch_id=batch_id,
            total_processed=len(results),
            fraud_count=fraud_count,
            genuine_count=genuine_count,
            results=results,
        )
    except Exception as e:
        logger.error(f"Batch upload error: {e}")
        raise HTTPException(500, f"Batch processing failed: {str(e)}")
