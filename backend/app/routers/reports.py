import datetime as dt
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import case, func, literal_column, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Account, Category, CategoryType, Transaction, User
from app.schemas_reports import CategoryReport, CategoryTotalRow, MonthlySummaryRow

router = APIRouter(prefix="/reports", tags=["reports"])


def check_date_range(date_from: dt.date | None, date_to: dt.date | None) -> None:
    if date_from and date_to and date_from > date_to:
        raise HTTPException(422, "date_from must be on or before date_to")


@router.get("/monthly-summary", response_model=list[MonthlySummaryRow])
def monthly_summary(
    date_from: dt.date | None = None,
    date_to: dt.date | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Income vs expenses for each month that has transactions."""
    check_date_range(date_from, date_to)

    zero = literal_column("0")
    month = func.to_char(Transaction.date, literal_column("'YYYY-MM'")).label("month")
    income = func.coalesce(
        func.sum(case((Category.type == CategoryType.income, Transaction.amount), else_=zero)), zero
    ).label("income")
    expenses = func.coalesce(
        func.sum(case((Category.type == CategoryType.expense, Transaction.amount), else_=zero)), zero
    ).label("expenses")

    stmt = (
        select(month, income, expenses)
        .select_from(Transaction)
        .join(Account, Transaction.account_id == Account.id)
        .join(Category, Transaction.category_id == Category.id)
        .where(Account.user_id == user.id)
        .group_by(month)
        .order_by(month)
    )
    if date_from:
        stmt = stmt.where(Transaction.date >= date_from)
    if date_to:
        stmt = stmt.where(Transaction.date <= date_to)

    rows = db.execute(stmt).all()
    return [
        MonthlySummaryRow(month=r.month, income=r.income, expenses=r.expenses, net=r.income - r.expenses)
        for r in rows
    ]


@router.get("/by-category", response_model=CategoryReport)
def by_category(
    type: CategoryType = CategoryType.expense,
    date_from: dt.date | None = None,
    date_to: dt.date | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Total per category (biggest first), for a pie chart or ranking."""
    check_date_range(date_from, date_to)

    total = func.sum(Transaction.amount).label("total")
    stmt = (
        select(Category.id, Category.name, total, func.count(Transaction.id).label("count"))
        .select_from(Transaction)
        .join(Account, Transaction.account_id == Account.id)
        .join(Category, Transaction.category_id == Category.id)
        .where(Account.user_id == user.id, Category.type == type)
        .group_by(Category.id, Category.name)
        .order_by(total.desc(), Category.name)
    )
    if date_from:
        stmt = stmt.where(Transaction.date >= date_from)
    if date_to:
        stmt = stmt.where(Transaction.date <= date_to)

    rows = db.execute(stmt).all()
    grand_total = sum((r.total for r in rows), Decimal("0"))
    return CategoryReport(
        type=type,
        total=grand_total,
        rows=[
            CategoryTotalRow(
                category_id=r.id,
                category=r.name,
                total=r.total,
                transactions=r.count,
                percent=(r.total / grand_total * 100).quantize(Decimal("0.1")),
            )
            for r in rows
        ],
    )
