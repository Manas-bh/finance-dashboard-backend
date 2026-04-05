from sqlalchemy.orm import Session
from app.models.record import Record

class RecordRepository:

    def create(self, db: Session, data: dict):
        try:
            record = Record(**data)
            db.add(record)
            db.commit()
            db.refresh(record)
            return record
        except Exception:
            db.rollback()
            raise

    def get_all(self, db: Session, filters: dict):
        query = db.query(Record)

        if filters.get("type"):
            query = query.filter(Record.type == filters["type"])

        if filters.get("category"):
            query = query.filter(Record.category == filters["category"])

        if filters.get("start_date"):
            query = query.filter(Record.date >= filters["start_date"])

        if filters.get("end_date"):
            query = query.filter(Record.date <= filters["end_date"])

        return query.all()

    def get_by_id(self, db: Session, record_id: str):
        return db.query(Record).filter(Record.id == record_id).first()

    def update(self, db: Session, record, data: dict):
        try:
            for key, value in data.items():
                setattr(record, key, value)
            db.commit()
            db.refresh(record)
            return record
        except Exception:
            db.rollback()
            raise

    def delete(self, db: Session, record):
        try:
            db.delete(record)
            db.commit()
        except Exception:
            db.rollback()
            raise