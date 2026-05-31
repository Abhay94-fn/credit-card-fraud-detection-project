"""
SQLAlchemy ORM models
"""
import datetime
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text
from backend.database import Base


class Transaction(Base):
    """Every prediction is stored here."""
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    # Raw input features (JSON string)
    input_features = Column(Text, nullable=False)
    # Prediction results
    fraud_probability = Column(Float, nullable=False)
    risk_score = Column(Float, nullable=False)
    prediction_label = Column(String(10), nullable=False)  # "FRAUD" or "GENUINE"
    confidence = Column(Float, nullable=False)
    reconstruction_error = Column(Float, nullable=False)
    threshold_used = Column(Float, nullable=False)
    # Metadata
    amount = Column(Float, nullable=True)
    ip_address = Column(String(50), nullable=True)
    is_flagged = Column(Boolean, default=False)
    response_time_ms = Column(Float, nullable=True)
    batch_id = Column(String(50), nullable=True)  # for batch uploads


class User(Base):
    """Admin users for JWT auth."""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default="admin")
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
