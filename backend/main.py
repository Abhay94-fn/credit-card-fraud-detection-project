"""
Credit Card Fraud Detection API
================================
FastAPI application - serves the ML model and static frontend.
"""
from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from backend.config import settings
from backend.database import init_db
from backend.utils.logger import logger

# ── Rate limiter ─────────────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup / shutdown events."""
    logger.info("Initializing database...")
    init_db()
    logger.info("Database ready.")
    # Pre-load ML model
    try:
        from backend.services.ml_service import get_config
        get_config()
    except Exception as e:
        logger.warning(f"Model not loaded at startup: {e}")
    yield
    logger.info("Shutting down...")


# ── App ──────────────────────────────────────────────────────────────
app = FastAPI(
    title="Credit Card Fraud Detection API",
    description="Deep Learning Autoencoder-based fraud detection system",
    version="1.0.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(",") if settings.CORS_ORIGINS != "*" else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ──────────────────────────────────────────────────────────
from backend.routers import auth, predict, history, analytics, batch, reports  # noqa

app.include_router(auth.router, prefix="/api")
app.include_router(predict.router, prefix="/api")
app.include_router(history.router, prefix="/api")
app.include_router(analytics.router, prefix="/api")
app.include_router(batch.router, prefix="/api")
app.include_router(reports.router, prefix="/api")

# ── Serve frontend static files ──────────────────────────────────────
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/", include_in_schema=False)
async def serve_index():
    index = FRONTEND_DIR / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {"message": "Credit Card Fraud Detection API is running. Visit /docs for API documentation."}


# Catch-all for frontend pages
@app.get("/{page}.html", include_in_schema=False)
async def serve_page(page: str):
    filepath = FRONTEND_DIR / f"{page}.html"
    if filepath.exists():
        return FileResponse(str(filepath))
    return {"error": "Page not found"}, 404


@app.get("/api/health")
def health_check():
    return {"status": "healthy", "version": "1.0.0"}
