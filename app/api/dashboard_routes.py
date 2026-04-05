from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.dashboard_service import DashboardService
from app.core.security import require_role

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])
service = DashboardService()

# Summary
@router.get("/summary")
def summary(
    db: Session = Depends(get_db),
    user=Depends(require_role(["viewer", "analyst", "admin"]))
):
    return service.get_summary(db)

# Category breakdown
@router.get("/categories")
def categories(
    db: Session = Depends(get_db),
    user=Depends(require_role(["analyst", "admin"]))
):
    return service.get_category_breakdown(db)

# Trends
@router.get("/trends")
def trends(
    db: Session = Depends(get_db),
    user=Depends(require_role(["analyst", "admin"]))
):
    return service.get_trends(db)

# Recent activity
@router.get("/recent")
def recent(
    db: Session = Depends(get_db),
    user=Depends(require_role(["viewer", "analyst", "admin"]))
):
    return service.get_recent(db)