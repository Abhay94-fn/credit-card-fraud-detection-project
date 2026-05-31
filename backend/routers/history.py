"""
/history - transaction history with pagination and CSV export
"""
import csv
import io
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc

from backend.database import get_db
from backend.models.schemas import HistoryResponse, TransactionRecord
from backend.models.db_models import Transaction
from backend.services.auth_service import get_current_user

router = APIRouter(prefix="/history", tags=["History"])


@router.get("", response_model=HistoryResponse)
def get_history(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    label: str = Query(None, description="Filter: FRAUD or GENUINE"),
    db: Session = Depends(get_db),
):
    """Get paginated transaction history."""
    q = db.query(Transaction)
    if label:
        q = q.filter(Transaction.prediction_label == label.upper())
    total = q.count()
    txns = (q.order_by(desc(Transaction.timestamp))
             .offset((page - 1) * per_page)
             .limit(per_page)
             .all())
    return HistoryResponse(
        total=total, page=page, per_page=per_page,
        transactions=[TransactionRecord.model_validate(t) for t in txns],
    )


@router.get("/export/csv")
def export_csv(db: Session = Depends(get_db)):
    """Export all transaction history as CSV."""
    txns = db.query(Transaction).order_by(desc(Transaction.timestamp)).all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "ID", "Timestamp", "Amount", "Fraud Probability", "Risk Score",
        "Label", "Confidence", "Reconstruction Error", "Flagged", "Response Time (ms)"
    ])
    for t in txns:
        writer.writerow([
            t.id, t.timestamp, t.amount, t.fraud_probability, t.risk_score,
            t.prediction_label, t.confidence, t.reconstruction_error,
            t.is_flagged, t.response_time_ms,
        ])
    output.seek(0)
    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=transaction_history.csv"},
    )
