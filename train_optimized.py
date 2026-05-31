import json
import pickle
import pandas as pd
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, callbacks
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, precision_recall_curve
from imblearn.over_sampling import SMOTE
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "creditcard.csv"
MODEL_DIR = BASE_DIR / "models"
MODEL_PATH = MODEL_DIR / "fraud_classifier.h5"
SCALER_PATH = MODEL_DIR / "scaler.pkl"
CONFIG_PATH = MODEL_DIR / "model_config.json"

def train_optimized_model():
    print("[1/5] Loading and Preparing Data...")
    if not DATA_PATH.exists():
        print(f"Error: {DATA_PATH} not found!")
        return

    df = pd.read_csv(DATA_PATH)
    X = df.drop(columns=['Class']).values
    y = df['Class'].values
    
    # Stratified Split to maintain class ratio
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    # Scaling - extremely important for Neural Networks
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # SMOTE Balancing - Creates synthetic fraud examples to help model learn
    print("[2/5] Applying SMOTE (Balancing minority class)...")
    sm = SMOTE(random_state=42)
    X_res, y_res = sm.fit_resample(X_train_scaled, y_train)
    print(f"       Balanced Training Set: {len(X_res)} samples ({sum(y_res)} fraud)")

    # Building a Deep Supervision Model
    print("[3/5] Building Deep Neural Network Classifier...")
    model = keras.Sequential([
        layers.Input(shape=(X.shape[1],)),
        layers.Dense(128, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.3),
        layers.Dense(64, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.2),
        layers.Dense(32, activation='relu'),
        layers.Dense(1, activation='sigmoid') # Sigmoid for 0-1 probability
    ])

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss='binary_crossentropy',
        metrics=[
            keras.metrics.BinaryAccuracy(name='accuracy'),
            keras.metrics.AUC(name='auc'),
            keras.metrics.Precision(name='precision'),
            keras.metrics.Recall(name='recall')
        ]
    )

    print("[4/5] Training Optimized Model (Maximum Accuracy Focus)...")
    # Early stopping to prevent overfitting
    early_stop = callbacks.EarlyStopping(
        monitor='val_auc', 
        mode='max', 
        patience=8, 
        restore_best_weights=True
    )
    
    model.fit(
        X_res, y_res,
        epochs=50,
        batch_size=1024,
        validation_split=0.15,
        callbacks=[early_stop],
        verbose=1
    )

    print("[5/5] Finalizing and Evaluating...")
    y_pred_prob = model.predict(X_test_scaled, verbose=0).flatten()
    
    # Find best threshold for F1-score (balancing Precision and Recall)
    precisions, recalls, thresholds = precision_recall_curve(y_test, y_pred_prob)
    f1_scores = 2 * (precisions * recalls) / (precisions + recalls + 1e-10)
    best_idx = np.argmax(f1_scores)
    best_threshold = float(thresholds[best_idx])
    
    y_pred = (y_pred_prob > best_threshold).astype(int)
    auc_val = float(roc_auc_score(y_test, y_pred_prob))
    cm = confusion_matrix(y_test, y_pred).tolist()
    
    print("\n✅ New Performance Report (Test Set):")
    print(classification_report(y_test, y_pred))
    print(f"ROC-AUC: {auc_val:.4f}")
    print(f"Optimum Threshold: {best_threshold:.4f}")

    # Artifact persistence
    MODEL_DIR.mkdir(exist_ok=True)
    model.save(MODEL_PATH)
    with open(SCALER_PATH, "wb") as f:
        pickle.dump(scaler, f)
        
    config = {
        "feature_names": list(df.drop(columns=['Class']).columns),
        "threshold": best_threshold,
        "roc_auc": auc_val,
        "confusion_matrix": cm,
        "is_supervised": True, # Flag for ml_service.py
        "training_stats": {
            "balanced_samples": len(X_res),
            "original_fraud_ratio": float(y.mean())
        }
    }
    with open(CONFIG_PATH, "w") as f:
        json.dump(config, f, indent=2)
    
    print(f"\n🚀 ALL DONE! Artifacts saved to {MODEL_DIR}")
    print(f"   • {MODEL_PATH.name} (The Brain)")
    print(f"   • {SCALER_PATH.name} (The Transformer)")
    print(f"   • {CONFIG_PATH.name} (The Manual)")

if __name__ == "__main__":
    train_optimized_model()
