from fastapi import HTTPException

from app.core.auth import create_access_token, verify_password
from app.repositories.user_repository import UserRepository


class AuthService:
    def __init__(self):
        self.repo = UserRepository()

    def login(self, db, email: str, password: str):
        user = self.repo.get_by_email(db, email)

        if not user or not verify_password(password, user.password):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        if not user.is_active:
            raise HTTPException(status_code=403, detail="User account is inactive")

        return {
            "access_token": create_access_token({"user_id": user.id}),
            "token_type": "bearer",
        }
