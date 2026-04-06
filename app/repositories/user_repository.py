from sqlalchemy.orm import Session
from app.models.user import User

class UserRepository:

    def create(self, db, user_data):
        try:
            user = User(**user_data)
            db.add(user)
            db.commit()
            db.refresh(user)
            return user
        except Exception:
            db.rollback()
            raise

    def get_all(self, db: Session):
        return db.query(User).all()

    def get_by_email(self, db: Session, email: str):
        return db.query(User).filter(User.email == email).first()

    def get_by_id(self, db: Session, user_id: str):
        return db.query(User).filter(User.id == user_id).first()

    def update(self, db: Session, user, data: dict):
        try:
            for key, value in data.items():
                setattr(user, key, value)
            db.commit()
            db.refresh(user)
            return user
        except Exception:
            db.rollback()
            raise
