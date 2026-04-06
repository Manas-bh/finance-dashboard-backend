from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.dashboard import (
    CategoryTotalResponse,
    DashboardSummaryResponse,
    MonthlyTrendResponse,
)
from app.schemas.record import RecordResponse
from app.services.dashboard_service import DashboardService
from app.core.security import require_role

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])
service = DashboardService()

# Summary
@router.get("/summary", response_model=DashboardSummaryResponse)
def summary(
    db: Session = Depends(get_db),
    user=Depends(require_role(["viewer", "analyst", "admin"]))
):
    return service.get_summary(db)

# Category breakdown
@router.get("/categories", response_model=list[CategoryTotalResponse])
def categories(
    db: Session = Depends(get_db),
    user=Depends(require_role(["analyst", "admin"]))
):
    return service.get_category_breakdown(db)

# Trends
@router.get("/trends", response_model=list[MonthlyTrendResponse])
def trends(
    db: Session = Depends(get_db),
    user=Depends(require_role(["analyst", "admin"]))
):
    return service.get_trends(db)

# Recent activity
@router.get("/recent", response_model=list[RecordResponse])
def recent(
    db: Session = Depends(get_db),
    user=Depends(require_role(["viewer", "analyst", "admin"]))
):
    return service.get_recent(db)
