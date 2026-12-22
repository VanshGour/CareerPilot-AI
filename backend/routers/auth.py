"""Authentication routes for candidate signup, login, and profile retrieval."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import auth as auth_utils
import models
import schemas
from database import get_db

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", response_model=schemas.Token, status_code=status.HTTP_201_CREATED)
def signup(user_in: schemas.UserSignup, db: Session = Depends(get_db)):
    """Register a new candidate account, hash credentials with bcrypt, and issue a JWT."""
    existing = db.query(models.User).filter(models.User.email == user_in.email.lower().strip()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists.",
        )

    hashed = auth_utils.hash_password(user_in.password)
    new_user = models.User(
        email=user_in.email.lower().strip(),
        full_name=user_in.full_name.strip(),
        hashed_password=hashed,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    token = auth_utils.create_access_token(data={"user_id": new_user.id, "sub": new_user.email})

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": new_user,
    }


@router.post("/login", response_model=schemas.Token)
def login(user_in: schemas.UserLogin, db: Session = Depends(get_db)):
    """Authenticate an existing user by email and password and return a JWT access token."""
    user = db.query(models.User).filter(models.User.email == user_in.email.lower().strip()).first()
    if not user or not auth_utils.verify_password(user_in.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    token = auth_utils.create_access_token(data={"user_id": user.id, "sub": user.email})

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": user,
    }


@router.get("/me", response_model=schemas.UserOut)
def get_current_user_profile(current_user: models.User = Depends(auth_utils.get_current_user)):
    """Return the authenticated user's profile from the validated JWT bearer token."""
    return current_user
