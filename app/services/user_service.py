from app.repositories.user_repository import UserRepository
from app.core.auth import hash_password

class UserService:
    def __init__(self):
        self.repo = UserRepository()

    def create_user(self, db, data):
        data = data.copy()
        data["password"] = hash_password(data["password"])
        return self.repo.create(db, data)

    def list_users(self, db):
        return self.repo.get_all(db)

    def update_user(self, db, user, data):
        data = data.copy()
        if "password" in data:
            data["password"] = hash_password(data["password"])
        return self.repo.update(db, user, data)