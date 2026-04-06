from app.repositories.record_repository import RecordRepository

class RecordService:
    def __init__(self):
        self.repo = RecordRepository()

    def create_record(self, db, data, user):
        data = data.copy()
        data["user_id"] = user.id
        return self.repo.create(db, data)

    def get_record(self, db, record_id: str):
        return self.repo.get_by_id(db, record_id)

    def get_records(self, db, filters):
        return self.repo.get_all(db, filters)

    def update_record(self, db, record, data):
        return self.repo.update(db, record, data)

    def delete_record(self, db, record):
        return self.repo.delete(db, record)
