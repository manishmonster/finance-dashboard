from decimal import Decimal

from pydantic import BaseModel

from app.models import CategoryType


class MonthlySummaryRow(BaseModel):
    month: str  # "YYYY-MM"
    income: Decimal
    expenses: Decimal
    net: Decimal  # income - expenses


class CategoryTotalRow(BaseModel):
    category_id: int
    category: str
    total: Decimal
    transactions: int
    percent: Decimal  # share of the grand total, e.g. 85.0


class CategoryReport(BaseModel):
    type: CategoryType
    total: Decimal
    rows: list[CategoryTotalRow]
