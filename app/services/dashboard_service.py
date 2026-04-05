from app.repositories.dashboard_repository import DashboardRepository

class DashboardService:
    def __init__(self):
        self.repo = DashboardRepository()

    def get_summary(self, db):
        return self.repo.get_summary(db)

    def get_category_breakdown(self, db):
        return self.repo.category_breakdown(db)

    def get_trends(self, db):
        return self.repo.monthly_trends(db)

    def get_recent(self, db):
        return self.repo.recent_transactions(db)