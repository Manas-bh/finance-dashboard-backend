from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from app.repositories.user_repository import UserRepository
from app.core.auth import hash_password

class UserService:
    def __init__(self):
        self.repo = UserRepository()

    def _ensure_email_available(self, db, email: str, exclude_user_id: str | None = None):
        existing = self.repo.get_by_email(db, email)
        if existing and existing.id != exclude_user_id:
            raise HTTPException(status_code=409, detail="Email already exists")

    def create_user(self, db, data):
        data = data.copy()
        self._ensure_email_available(db, data["email"])
        data["password"] = hash_password(data["password"])
        try:
            return self.repo.create(db, data)
        except IntegrityError as exc:
            raise HTTPException(status_code=409, detail="Email already exists") from exc

    def list_users(self, db):
        return self.repo.get_all(db)

    def update_user(self, db, user, data):
        data = data.copy()
        if "email" in data:
            self._ensure_email_available(db, data["email"], exclude_user_id=user.id)
        if "password" in data:
            data["password"] = hash_password(data["password"])
        try:
            return self.repo.update(db, user, data)
        except IntegrityError as exc:
            raise HTTPException(status_code=409, detail="Email already exists") from exc
