"""
/auth - JWT-based admin login
"""
from fastapi import APIRouter, HTTPException, status, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.schemas import LoginRequest, TokenResponse
from backend.models.db_models import User
from backend.services.auth_service import (
    verify_password, create_access_token, hash_password, get_current_user,
)
from backend.config import settings

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate admin user and return JWT."""
    # Check built-in admin first
    if (body.username == settings.ADMIN_USERNAME
            and body.password == settings.ADMIN_PASSWORD):
        token = create_access_token({"sub": body.username, "role": "admin"})
        return TokenResponse(access_token=token)

    # Check DB users
    user = db.query(User).filter(User.username == body.username).first()
    if not user or not verify_password(body.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Invalid credentials")
    token = create_access_token({"sub": user.username, "role": user.role})
    return TokenResponse(access_token=token)


@router.get("/me")
def get_me(current_user: dict = Depends(get_current_user)):
    """Return current authenticated user info."""
    return current_user


@router.post("/register", status_code=201)
def register(body: LoginRequest, db: Session = Depends(get_db),
             current_user: dict = Depends(get_current_user)):
    """Register a new admin user (requires existing admin auth)."""
    if db.query(User).filter(User.username == body.username).first():
        raise HTTPException(400, "Username already exists")
    user = User(username=body.username, hashed_password=hash_password(body.password))
    db.add(user)
    db.commit()
    return {"message": f"User '{body.username}' created"}
