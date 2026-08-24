from fastapi import APIRouter, Depends
from models import User
from schemas.User import UserResponse
from dependencies.auth import get_current_user, admin_required
from sqlalchemy.orm import Session
from db.database import get_db

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/", response_model=list[UserResponse])
def get_users(
    name: str | None = None,
    email: str | None = None,
    is_active: bool | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    query = db.query(User)

    if name:
        query = query.filter(User.full_name.contains(name))
    if email:
        query = query.filter(User.email.contains(email))
    if is_active is not None:
        query = query.filter(User.is_active == is_active)

    return query.all()