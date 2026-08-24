from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from datetime import datetime, timedelta, timezone

from schemas.User import UserResponse, UserCreate, UserLogin
from db.database import get_db
from models import User
from core.security import (
    hash_password,
    verify_password,
    SECRET_KEY,
    JWT_ALGORITHM
)

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user.email).first()
    
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail= "Email đã tồn tại"
        )
        
    new_user = User(
        email = user.email,
        full_name = user.full_name,
        password_hash = hash_password(user.password),
        role = "USER",
        is_active = True
    )   
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user

@router.post("/login")
def login(user: UserLogin, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.email == user.email).first()

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Email hoặc password không đúng"
        )
        
    if not existing_user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Tài khoản đã bị vô hiệu hóa"
        )

    if not verify_password(user.password, existing_user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Email hoặc password không đúng"
        )

    expire = datetime.now(timezone.utc) + timedelta(minutes=30)
    
    access_token = jwt.encode(
        {
            "user_id": existing_user.id,
            "role": existing_user.role,
            "exp": expire
        },
        SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }



