from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date

from app.db.session import get_db
from app.schemas.record import RecordCreate, RecordResponse, RecordTypeEnum, RecordUpdate
from app.services.record_service import RecordService
from app.core.security import require_role

router = APIRouter(prefix="/records", tags=["Records"])
service = RecordService()

# Create record (Admin only)
@router.post("/", response_model=RecordResponse)
def create_record(
    payload: RecordCreate,
    db: Session = Depends(get_db),
    user=Depends(require_role(["admin"]))
):
    return service.create_record(db, payload.model_dump(), user)

# Get a single record (Analyst/Admin)
@router.get("/{record_id}", response_model=RecordResponse)
def get_record(
    record_id: str,
    db: Session = Depends(get_db),
    user=Depends(require_role(["analyst", "admin"]))
):
    record = service.get_record(db, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    return record

# Get records with filters (Analyst/Admin)
@router.get("/", response_model=list[RecordResponse])
def get_records(
    type: RecordTypeEnum | None = None,
    category: str | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
    db: Session = Depends(get_db),
    user=Depends(require_role(["analyst", "admin"]))
):
    filters = {
        "type": type,
        "category": category,
        "start_date": start_date,
        "end_date": end_date
    }
    return service.get_records(db, filters)

# Update record
@router.put("/{record_id}", response_model=RecordResponse)
def update_record(
    record_id: str,
    payload: RecordUpdate,
    db: Session = Depends(get_db),
    user=Depends(require_role(["admin"]))
):
    record = service.repo.get_by_id(db, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    return service.update_record(db, record, payload.model_dump(exclude_unset=True))

# Delete record
@router.delete("/{record_id}")
def delete_record(
    record_id: str,
    db: Session = Depends(get_db),
    user=Depends(require_role(["admin"]))
):
    record = service.repo.get_by_id(db, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Record not found")

    service.delete_record(db, record)
    return {"message": "Deleted successfully"}
