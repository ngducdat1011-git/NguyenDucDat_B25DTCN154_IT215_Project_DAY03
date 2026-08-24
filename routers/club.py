from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from db.database import get_db
from models import User
from schemas import ClubCreate, ClubUpdate, ClubResponse, ClubMemberResponse
from schemas.Activity import ClubActivityCreate, ClubActivityResponse
from dependencies.auth import get_current_user
from services import club as club_service

router = APIRouter(prefix="/clubs", tags=["Clubs"])


class MemberAddRequest(BaseModel):
    user_id: int
    role: str = "USER"


@router.post("/", response_model=ClubResponse)
def create_club(club: ClubCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return club_service.create_club(db, current_user, club.name, club.description)


@router.get("/", response_model=list[ClubResponse])
def get_clubs(search: str | None = Query(default=None), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return club_service.get_clubs(db, current_user, search)


@router.get("/{club_id}", response_model=ClubResponse)
def get_club_detail(club_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return club_service.get_club_detail(db, current_user, club_id)


@router.put("/{club_id}", response_model=ClubResponse)
def update_club(club_id: int, club_data: ClubCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return club_service.update_club(db, current_user, club_id, club_data.name, club_data.description)


@router.patch("/{club_id}", response_model=ClubResponse)
def patch_club(club_id: int, club_data: ClubUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return club_service.patch_club(db, current_user, club_id, club_data.model_dump(exclude_unset=True))


@router.delete("/{club_id}")
def delete_club(club_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    club_service.delete_club(db, current_user, club_id)
    return {"detail": "Đã xóa câu lạc bộ"}


@router.get("/{club_id}/members", response_model=list[ClubMemberResponse])
def get_club_members(club_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return club_service.get_club_members(db, club_id)


@router.post("/{club_id}/members", response_model=ClubMemberResponse)
def add_club_member(club_id: int, member_data: MemberAddRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return club_service.add_club_member(db, current_user, club_id, member_data.user_id, member_data.role)


@router.delete("/{club_id}/members/{user_id}")
def remove_club_member(club_id: int, user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    club_service.remove_club_member(db, current_user, club_id, user_id)
    return {"detail": "Đã xóa thành viên thành công"}


@router.post("/{club_id}/activities", response_model=ClubActivityResponse)
def create_club_activity(club_id: int, activity_data: ClubActivityCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return club_service.create_club_activity(db, current_user, club_id, activity_data)


@router.get("/{club_id}/activities", response_model=list[ClubActivityResponse])
def get_club_activities(
    club_id: int,
    status: str | None = Query(default=None),
    priority: str | None = Query(default=None),
    assignee_id: int | None = Query(default=None),
    search: str | None = Query(default=None),
    sort_by: str = Query(default="created_at"),
    order: str = Query(default="desc"),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return club_service.get_club_activities(db, current_user, club_id, status, priority, assignee_id, search, sort_by, order, limit, offset)