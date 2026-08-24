from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from db.database import get_db
from models import Club, User
from models.ClubMember import ClubMember
from models.Activity import ClubActivity
from schemas.Activity import ClubActivityUpdate, ClubActivityResponse
from dependencies.auth import get_current_user

router = APIRouter(
    prefix="/activities",
    tags=["Activities"]
)

# ==================== CHI TIẾT HOẠT ĐỘNG ====================
@router.get("/{activity_id}", response_model=ClubActivityResponse)
def get_activity_detail(
    activity_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    activity = db.query(ClubActivity).filter(ClubActivity.id == activity_id).first()
    if not activity:
        raise HTTPException(status_code=404, detail="Hoạt động không tồn tại")
        
    club = db.query(Club).filter(Club.id == activity.club_id).first()
    member = db.query(ClubMember).filter(
        ClubMember.club_id == activity.club_id, 
        ClubMember.user_id == current_user.id
    ).first()
    
    if not member and club.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Chỉ thành viên mới xem được hoạt động này")
        
    return activity

# ==================== CẬP NHẬT HOẠT ĐỘNG ====================
@router.patch("/{activity_id}", response_model=ClubActivityResponse)
def update_activity(
    activity_id: int,
    activity_data: ClubActivityUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    activity = db.query(ClubActivity).filter(ClubActivity.id == activity_id).first()
    if not activity:
        raise HTTPException(status_code=404, detail="Hoạt động không tồn tại")
        
    club = db.query(Club).filter(Club.id == activity.club_id).first()
    is_owner = (club.owner_id == current_user.id)
    is_assignee = (activity.assignee_id == current_user.id)
    
    member = db.query(ClubMember).filter(
        ClubMember.club_id == activity.club_id, 
        ClubMember.user_id == current_user.id
    ).first()
    
    if not is_owner and not (member and member.role == "OWNER"):
        # Không phải OWNER
        if is_assignee:
            # ASSIGNEE chỉ được cập nhật status
            update_data = activity_data.model_dump(exclude_unset=True)
            allowed_keys = {"status"}
            if any(key not in allowed_keys for key in update_data):
                raise HTTPException(status_code=403, detail="ASSIGNEE chỉ được phép cập nhật status")
        else:
            # MEMBER bình thường không được sửa
            raise HTTPException(status_code=403, detail="Chỉ OWNER hoặc ASSIGNEE mới được sửa hoạt động này")

    # Kiểm tra assignee mới có hợp lệ không
    update_data = activity_data.model_dump(exclude_unset=True)
    if "assignee_id" in update_data and update_data["assignee_id"] is not None:
        new_assignee_id = update_data["assignee_id"]
        assignee_member = db.query(ClubMember).filter(
            ClubMember.club_id == activity.club_id, 
            ClubMember.user_id == new_assignee_id
        ).first()
        assignee_is_owner = (club.owner_id == new_assignee_id)
        if not assignee_member and not assignee_is_owner:
            raise HTTPException(status_code=400, detail="Người được giao phải là thành viên câu lạc bộ")

    for key, value in update_data.items():
        setattr(activity, key, value)
        
    db.commit()
    db.refresh(activity)
    return activity

# ==================== XÓA HOẠT ĐỘNG ====================
@router.delete("/{activity_id}")
def delete_activity(
    activity_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    activity = db.query(ClubActivity).filter(ClubActivity.id == activity_id).first()
    if not activity:
        raise HTTPException(status_code=404, detail="Hoạt động không tồn tại")
        
    club = db.query(Club).filter(Club.id == activity.club_id).first()
    member = db.query(ClubMember).filter(
        ClubMember.club_id == activity.club_id, 
        ClubMember.user_id == current_user.id
    ).first()
    
    is_owner = (club.owner_id == current_user.id) or (member and member.role == "OWNER")
    if not is_owner:
        raise HTTPException(status_code=403, detail="Chỉ OWNER mới được phép xóa hoạt động")
        
    db.delete(activity)
    db.commit()
    return {"detail": "Đã xóa hoạt động câu lạc bộ thành công"}
