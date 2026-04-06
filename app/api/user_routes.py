from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import UserCreate, UserResponse, UserUpdate
from app.services.user_service import UserService
from app.core.security import require_role

router = APIRouter(prefix="/users", tags=["Users"])
service = UserService()

# Create user (Admin only)
@router.post("/", response_model=UserResponse)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    user=Depends(require_role(["admin"]))
):
    return service.create_user(db, payload.model_dump())

# List users (Admin only)
@router.get("/", response_model=list[UserResponse])
def list_users(
    db: Session = Depends(get_db),
    user=Depends(require_role(["admin"]))
):
    return service.list_users(db)

# Update user role/status
@router.patch("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: str,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    user=Depends(require_role(["admin"]))
):
    existing = service.repo.get_by_id(db, user_id)
    if not existing:
        raise HTTPException(status_code=404, detail="User not found")

    return service.update_user(db, existing, payload.model_dump(exclude_unset=True))
