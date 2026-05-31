# FraudGuard AI — Credit Card Fraud Detection System

A production-ready full-stack web application for detecting credit card fraud using deep learning autoencoders.

## Features

### Deep Learning Model
- Autoencoder-based anomaly detection trained on normal transactions
- Reconstruction error threshold for fraud identification
- ROC-AUC evaluated, precision-recall optimized threshold

### Backend (FastAPI)
- `/api/predict` — Single transaction fraud prediction
- `/api/batch/upload` — Batch CSV fraud detection
- `/api/auth/login` — JWT-based admin authentication
- `/api/history` — Paginated transaction history with CSV export
- `/api/analytics/summary` — Dashboard statistics
- `/api/analytics/timeline` — Timeline chart data
- `/api/analytics/model-info` — Model metrics (ROC, confusion matrix)
- `/api/reports/pdf/{id}` — PDF fraud report generation
- Rate limiting, CORS, Swagger docs at `/docs`

### Frontend (7 Pages)
1. **Landing Page** — Hero section, live stats, risk timeline, fraud alerts
2. **Prediction Scanner** — Transaction form, threshold slider, explainable AI
3. **Real-Time Simulator** — Live transaction stream with voice alerts
4. **Analytics Dashboard** — 4 interactive charts, batch CSV upload (drag and drop)
5. **Transaction History** — Filterable table with pagination, CSV/PDF export
6. **Model Insights** — ROC curve, confusion matrix, architecture visualization
7. **Admin Login** — JWT authentication

### Advanced Features
- Dark/Light theme toggle
- Voice alerts for fraud detection (Web Speech API)
- Downloadable PDF fraud reports
- CSV history export
- Explainable AI (top anomalous features)
- Threshold adjustment slider
- Chart.js visualizations
- Glassmorphism design with neon risk indicators
- Responsive mobile design
- Real-time transaction simulator
- Drag and drop CSV batch upload

## Quick Start

### 1. Install dependencies
```bash
# Requires Python 3.11 (for TensorFlow compatibility)
py -3.11 -m venv .venv311
.venv311\Scripts\activate
pip install -r requirements.txt
```

### 2. Train the model
```bash
python train_model.py
```

### 3. Run the server
```bash
uvicorn backend.main:app --reload --port 8000
```

### 4. Open in browser
- **App**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Admin**: admin / admin123

## Project Structure
```
├── backend/
│   ├── main.py              # FastAPI entry point
│   ├── config.py             # Settings from .env
│   ├── database.py           # SQLAlchemy + SQLite
│   ├── models/
│   │   ├── db_models.py      # ORM models
│   │   └── schemas.py        # Pydantic schemas
│   ├── routers/
│   │   ├── predict.py        # /predict endpoint
│   │   ├── auth.py           # JWT login
│   │   ├── history.py        # Transaction history
│   │   ├── analytics.py      # Dashboard APIs
│   │   ├── batch.py          # CSV batch upload
│   │   └── reports.py        # PDF generation
│   └── services/
│       ├── ml_service.py     # Model loading & prediction
│       ├── auth_service.py   # JWT handling
│       └── report_service.py # PDF report generation
├── frontend/
│   ├── index.html            # Landing page
│   ├── predict.html          # Fraud prediction form
│   ├── simulator.html        # Real-time simulator
│   ├── dashboard.html        # Analytics dashboard
│   ├── history.html          # Transaction history
│   ├── insights.html         # Model insights
│   ├── login.html            # Admin login
│   ├── css/styles.css        # Design system
│   └── js/app.js             # Core utilities
├── models/                   # Trained model artifacts
├── database/                 # SQLite database
├── reports/                  # Generated PDF reports
├── train_model.py            # Model training script
├── requirements.txt          # Python dependencies
├── Procfile                  # Render/Railway
├── .env                      # Environment config
└── README.md
```

## Environment Variables
| Variable | Default | Description |
|----------|---------|-------------|
| `SECRET_KEY` | `super-secret-...` | JWT signing key |
| `ADMIN_USERNAME` | `admin` | Default admin user |
| `ADMIN_PASSWORD` | `admin123` | Default admin password |
| `DATABASE_URL` | `sqlite:///...` | Database connection |
| `CORS_ORIGINS` | `*` | Allowed origins |

## Tech Stack
- **ML**: TensorFlow/Keras, scikit-learn, SMOTE
- **Backend**: FastAPI, SQLAlchemy, Pydantic, python-jose
- **Frontend**: HTML5, CSS3, JavaScript, Chart.js
- **Database**: SQLite
- **PDF**: fpdf2
- **Deployment**: Render, Railway
