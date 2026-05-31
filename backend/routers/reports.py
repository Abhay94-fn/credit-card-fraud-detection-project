"""
/reports - PDF report generation and download
"""
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import json

from backend.database import get_db
from backend.models.db_models import Transaction
from backend.services.report_service import generate_pdf_report

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("/pdf/{transaction_id}")
def download_pdf_report(transaction_id: int, db: Session = Depends(get_db)):
    """Generate and download a PDF fraud report for a specific transaction."""
    txn = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not txn:
        raise HTTPException(404, "Transaction not found")

    txn_data = {
        "prediction_label": txn.prediction_label,
        "fraud_probability": txn.fraud_probability,
        "risk_score": txn.risk_score,
        "confidence": txn.confidence,
        "reconstruction_error": txn.reconstruction_error,
        "threshold_used": txn.threshold_used,
        "response_time_ms": txn.response_time_ms,
        "explanation": [],  # Would need to re-run for full explanation
    }

    filepath = generate_pdf_report(txn_data, transaction_id)
    return FileResponse(
        filepath,
        media_type="application/pdf",
        filename=Path(filepath).name,
    )
