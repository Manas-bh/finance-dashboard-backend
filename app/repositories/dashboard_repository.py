from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.record import Record

class DashboardRepository:

    def get_summary(self, db: Session):
        total_income = db.query(func.sum(Record.amount))\
            .filter(Record.type == "income").scalar() or 0

        total_expense = db.query(func.sum(Record.amount))\
            .filter(Record.type == "expense").scalar() or 0

        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "net_balance": total_income - total_expense
        }

    def category_breakdown(self, db: Session):
        results = db.query(
            Record.category,
            func.sum(Record.amount)
        ).group_by(Record.category).all()

        return [{"category": r[0], "total": r[1]} for r in results]

    def monthly_trends(self, db: Session):
        results = db.query(
            func.strftime("%Y-%m", Record.date),  # SQLite
            func.sum(Record.amount)
        ).group_by(func.strftime("%Y-%m", Record.date)).all()

        return [{"month": r[0], "total": r[1]} for r in results]

    def recent_transactions(self, db: Session):
        return db.query(Record)\
            .order_by(Record.created_at.desc())\
            .limit(5).all()