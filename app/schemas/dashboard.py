from pydantic import BaseModel


class DashboardSummaryResponse(BaseModel):
    total_income: float
    total_expense: float
    net_balance: float


class CategoryTotalResponse(BaseModel):
    category: str
    total: float


class MonthlyTrendResponse(BaseModel):
    month: str
    total: float
