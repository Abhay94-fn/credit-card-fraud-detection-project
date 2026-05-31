"""
ML Service - loads model, scaler, config and runs predictions.
"""
import json
import pickle
import time
from pathlib import Path
from typing import List, Optional

import numpy as np
from backend.config import settings

# Lazy-loaded globals
_model = None
_scaler = None
_config = None


def _load_artifacts():
    """Load model, scaler, and config on first call."""
    global _model, _scaler, _config
    if _model is not None:
        return

    import os
    os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
    from tensorflow import keras

    print("[ML] Loading model...")
    _model = keras.models.load_model(settings.MODEL_PATH, compile=False)
    _model.compile(optimizer="adam", loss="mse")

    print("[ML] Loading scaler...")
    with open(settings.SCALER_PATH, "rb") as f:
        _scaler = pickle.load(f)

    print("[ML] Loading config...")
    with open(settings.CONFIG_PATH, "r") as f:
        _config = json.load(f)

    print("[ML] All artifacts loaded successfully.")


def get_config() -> dict:
    _load_artifacts()
    return _config


def predict_single(features: dict, custom_threshold: Optional[float] = None) -> dict:
    """
    Run a single prediction.
    Returns fraud_probability, risk_score, label, confidence, reconstruction_error.
    """
    _load_artifacts()
    start = time.perf_counter()

    # Build feature vector in correct order
    feature_names = _config["feature_names"]
    vec = np.array([[features.get(f, 0.0) for f in feature_names]], dtype=np.float32)

    # Scale
    vec_scaled = _scaler.transform(vec)
    
    is_supervised = _config.get("is_supervised", False)
    threshold = custom_threshold if custom_threshold is not None else _config["threshold"]

    if is_supervised:
        # --- Supervised Classifier Path ---
        fraud_prob_raw = float(_model.predict(vec_scaled, verbose=0)[0][0])
        mse = 0.0
        fraud_prob = fraud_prob_raw
        
        risk_score = min(100.0, max(0.0, fraud_prob * 100))
        is_fraud = fraud_prob > threshold
        label = "FRAUD" if is_fraud else "GENUINE"
        
        if is_fraud:
            confidence = min(99.9, max(50.0, 50 + (fraud_prob - threshold) / (1.0 - threshold + 1e-10) * 50))
        else:
            confidence = min(99.9, max(50.0, 50 + (threshold - fraud_prob) / (threshold + 1e-10) * 50))
            
        # Explanation based on extreme feature values
        top_indices = np.argsort(np.abs(vec_scaled[0]))[::-1][:5]
        explanation = []
        if is_fraud:
            for i in top_indices:
                explanation.append(f"Feature '{feature_names[i]}' has highly unusual value ({vec_scaled[0][i]:.2f} std devs)")
            explanation.append("Transaction pattern classified as fraudulent by deep neural network.")
        else:
            explanation.append("Transaction pattern matches genuine behavior.")
    else:
        # --- Autoencoder Path ---
        reconstruction = _model.predict(vec_scaled, verbose=0)
        mse = float(np.mean(np.square(vec_scaled - reconstruction)))

        normal_mean = _config.get("normal_mse_mean", 0.0)
        normal_std = _config.get("normal_mse_std", 1.0)

        z_score = (mse - normal_mean) / (normal_std + 1e-10)
        fraud_prob = min(1.0, max(0.0, 1.0 / (1 + np.exp(-0.5 * (z_score - 3)))))

        risk_score = min(100.0, max(0.0, fraud_prob * 100))
        is_fraud = mse > threshold
        label = "FRAUD" if is_fraud else "GENUINE"

        if is_fraud:
            confidence = min(99.9, max(50.0, 50 + (mse - threshold) / (threshold + 1e-10) * 50))
        else:
            confidence = min(99.9, max(50.0, 50 + (threshold - mse) / (threshold + 1e-10) * 50))
            
        explanation = _explain(vec_scaled[0], reconstruction[0], feature_names, is_fraud)

    elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        "fraud_probability": round(fraud_prob, 6),
        "risk_score": round(risk_score, 2),
        "prediction_label": label,
        "confidence": round(confidence, 2),
        "reconstruction_error": round(mse, 8),
        "threshold_used": round(threshold, 8),
        "response_time_ms": round(elapsed_ms, 2),
        "explanation": explanation,
    }


def _explain(original: np.ndarray, reconstructed: np.ndarray,
             feature_names: list, is_fraud: bool) -> List[str]:
    """Simple explainability: identify features with highest reconstruction error."""
    diffs = np.abs(original - reconstructed)
    top_indices = np.argsort(diffs)[::-1][:5]
    reasons = []
    if is_fraud:
        for i in top_indices:
            reasons.append(
                f"Feature '{feature_names[i]}' has high anomaly score "
                f"(error: {diffs[i]:.4f})"
            )
        reasons.append("Transaction pattern deviates significantly from normal behavior")
    else:
        reasons.append("Transaction pattern matches normal behavior within expected range")
    return reasons


def predict_batch(transactions: list, custom_threshold: Optional[float] = None) -> list:
    """Run predictions on a batch of transactions."""
    return [predict_single(t, custom_threshold) for t in transactions]
