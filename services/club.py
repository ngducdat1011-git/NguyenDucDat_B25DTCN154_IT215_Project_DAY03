from sqlalchemy.orm import Session
from sqlalchemy import or_
from fastapi import HTTPException
from models import Club, User
from models.ClubMember import ClubMember
from models.Activity import ClubActivity


def get_club_or_404(db: Session, club_id: int) -> Club:
    club = db.query(Club).filter(Club.id == club_id).first()
    if not club:
        raise HTTPException(status_code=404, detail="Câu lạc bộ không tồn tại")
    return club


def is_club_member(db: Session, club: Club, user_id: int) -> bool:
    if club.owner_id == user_id:
        return True
    member = db.query(ClubMember).filter(
        ClubMember.club_id == club.id, ClubMember.user_id == user_id
    ).first()
    return member is not None



def create_club(db: Session, current_user: User, name: str, description: str | None):
    new_club = Club(name=name, description=description, owner_id=current_user.id)
    db.add(new_club)
    db.commit()
    db.refresh(new_club)

    db.add(ClubMember(club_id=new_club.id, user_id=current_user.id, role="OWNER"))
    db.commit()
    return new_club


def get_clubs(db: Session, current_user: User, search: str | None):
    query = db.query(Club).outerjoin(ClubMember, Club.id == ClubMember.club_id).filter(
        or_(Club.owner_id == current_user.id, ClubMember.user_id == current_user.id)
    )
    if search:
        query = query.filter(Club.name.ilike(f"%{search}%"))
    return query.distinct().all()


def get_club_detail(db: Session, current_user: User, club_id: int):
    club = get_club_or_404(db, club_id)
    if not is_club_member(db, club, current_user.id):
        raise HTTPException(status_code=403, detail="Chỉ thành viên câu lạc bộ mới được xem")
    return club


def update_club(db: Session, current_user: User, club_id: int, name: str, description: str | None):
    club = get_club_or_404(db, club_id)
    if club.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Chỉ OWNER mới được sửa câu lạc bộ")

    club.name = name
    club.description = description
    db.commit()
    db.refresh(club)
    return club


def patch_club(db: Session, current_user: User, club_id: int, update_data: dict):
    club = get_club_or_404(db, club_id)
    if club.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Chỉ OWNER mới được sửa câu lạc bộ")

    for key, value in update_data.items():
        setattr(club, key, value)
    db.commit()
    db.refresh(club)
    return club


def delete_club(db: Session, current_user: User, club_id: int):
    club = get_club_or_404(db, club_id)
    if club.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Không có quyền xóa câu lạc bộ")

    db.query(ClubActivity).filter(ClubActivity.club_id == club_id).delete()
    db.query(ClubMember).filter(ClubMember.club_id == club_id).delete()
    db.delete(club)
    db.commit()


def get_club_members(db: Session, current_user: User, club_id: int):

    club = get_club_or_404(db, club_id)

    if not is_club_member(db, club, current_user.id):
        raise HTTPException(
            status_code=403,
            detail="Chỉ thành viên câu lạc bộ mới được xem danh sách thành viên"
        )

    return db.query(ClubMember).filter(
        ClubMember.club_id == club_id
    ).all()
    
    
def add_club_member(db: Session, current_user: User, club_id: int, user_id: int, role: str):
    club = get_club_or_404(db, club_id)
    if club.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Chỉ OWNER mới được thêm thành viên")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User không tồn tại")

    existing_member = db.query(ClubMember).filter(
        ClubMember.club_id == club_id, ClubMember.user_id == user_id
    ).first()
    if existing_member:
        raise HTTPException(status_code=400, detail="User đã là thành viên của câu lạc bộ")

    new_member = ClubMember(club_id=club_id, user_id=user_id, role=role)
    db.add(new_member)
    db.commit()
    db.refresh(new_member)
    return new_member


def remove_club_member(db: Session, current_user: User, club_id: int, user_id: int):
    club = get_club_or_404(db, club_id)
    if club.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Chỉ OWNER mới được xóa thành viên")

    member = db.query(ClubMember).filter(
        ClubMember.club_id == club_id, ClubMember.user_id == user_id
    ).first()
    if not member:
        raise HTTPException(status_code=404, detail="Thành viên không tồn tại trong câu lạc bộ")

    if member.role == "OWNER":
        owner_count = db.query(ClubMember).filter(
            ClubMember.club_id == club_id, ClubMember.role == "OWNER"
        ).count()
        if owner_count <= 1:
            raise HTTPException(status_code=400, detail="Không thể xóa OWNER cuối cùng của câu lạc bộ")

    db.delete(member)
    db.commit()


def create_club_activity(db: Session, current_user: User, club_id: int, activity_data):
    club = get_club_or_404(db, club_id)
    if not is_club_member(db, club, current_user.id):
        raise HTTPException(status_code=403, detail="Chỉ thành viên mới được tạo hoạt động")

    if activity_data.assignee_id and not is_club_member(db, club, activity_data.assignee_id):
        raise HTTPException(status_code=400, detail="Người được giao phải là thành viên câu lạc bộ")

    new_activity = ClubActivity(
        club_id=club_id,
        title=activity_data.title,
        description=activity_data.description,
        assignee_id=activity_data.assignee_id,
        status=activity_data.status,
        priority=activity_data.priority,
        due_date=activity_data.due_date
    )
    db.add(new_activity)
    db.commit()
    db.refresh(new_activity)
    return new_activity


def get_club_activities(
    db: Session, current_user: User, club_id: int,
    status: str | None, priority: str | None, assignee_id: int | None, search: str | None,
    sort_by: str, order: str, limit: int, offset: int
):
    club = get_club_or_404(db, club_id)
    if not is_club_member(db, club, current_user.id):
        raise HTTPException(status_code=403, detail="Chỉ thành viên mới xem được hoạt động")

    query = db.query(ClubActivity).filter(ClubActivity.club_id == club_id)
    if status:
        query = query.filter(ClubActivity.status == status)
    if priority:
        query = query.filter(ClubActivity.priority == priority)
    if assignee_id is not None:
        query = query.filter(ClubActivity.assignee_id == assignee_id)
    if search:
        query = query.filter(ClubActivity.title.like(f"%{search}%"))

    if sort_by == "due_date":
        if order == "asc":
            query = query.order_by(ClubActivity.due_date.asc())
        else:
            query = query.order_by(ClubActivity.due_date.desc())
    else:
        if order == "asc":
            query = query.order_by(ClubActivity.created_at.asc())
        else:
            query = query.order_by(ClubActivity.created_at.desc())

    return query.offset(offset).limit(limit).all()