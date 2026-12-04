from decimal import Decimal

from pydantic import BaseModel


class MonthlySummaryRow(BaseModel):
    month: str  # "YYYY-MM"
    income: Decimal
    expenses: Decimal
    net: Decimal  # income - expenses
