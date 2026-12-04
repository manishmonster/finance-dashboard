"""Fill the database with realistic demo data (about 6 months).

Run:   docker compose exec api python -m app.seed
Login: demo@example.com / demo-password-123

Running it again deletes the demo user and recreates it, so it is safe to repeat.
"""
import datetime as dt
import random
from decimal import Decimal

from sqlalchemy import delete

from app.database import SessionLocal
from app.models import Account, AccountType, Category, CategoryType, Transaction, User
from app.security import hash_password

DEMO_EMAIL = "demo@example.com"
DEMO_PASSWORD = "demo-password-123"
MONTHS = 6


def month_start(today: dt.date, months_back: int) -> dt.date:
    year, month = today.year, today.month - months_back
    while month <= 0:
        month += 12
        year -= 1
    return dt.date(year, month, 1)


def money(rng: random.Random, low: float, high: float) -> Decimal:
    return Decimal(str(round(rng.uniform(low, high), 2)))


def main() -> None:
    rng = random.Random(42)  # fixed seed: same data every run
    today = dt.date.today()

    with SessionLocal() as db:
        # Foreign keys use ON DELETE CASCADE, so this removes the demo user's data too.
        db.execute(delete(User).where(User.email == DEMO_EMAIL))
        db.commit()

        user = User(email=DEMO_EMAIL, password_hash=hash_password(DEMO_PASSWORD))
        db.add(user)
        db.flush()

        accounts = {
            "bank": Account(user_id=user.id, name="Everyday Bank", type=AccountType.bank),
            "card": Account(user_id=user.id, name="Credit Card", type=AccountType.card),
            "cash": Account(user_id=user.id, name="Wallet", type=AccountType.cash),
        }
        db.add_all(accounts.values())

        categories = {}
        for name, kind in (
            ("Salary", CategoryType.income),
            ("Freelance", CategoryType.income),
            ("Rent", CategoryType.expense),
            ("Utilities", CategoryType.expense),
            ("Groceries", CategoryType.expense),
            ("Dining out", CategoryType.expense),
            ("Transport", CategoryType.expense),
            ("Entertainment", CategoryType.expense),
        ):
            categories[name] = Category(user_id=user.id, name=name, type=kind)
        db.add_all(categories.values())
        db.flush()

        transactions: list[Transaction] = []

        def add(account: str, category: str, amount: Decimal, date: dt.date, note: str | None = None):
            if date > today:  # don't invent transactions in the future
                return
            transactions.append(
                Transaction(
                    account_id=accounts[account].id,
                    category_id=categories[category].id,
                    amount=amount,
                    date=date,
                    note=note,
                )
            )

        for back in range(MONTHS - 1, -1, -1):
            start = month_start(today, back)

            def day(n: int) -> dt.date:
                return start.replace(day=n)

            add("bank", "Salary", money(rng, 2900, 3100), day(1), "Monthly salary")
            add("bank", "Rent", Decimal("900.00"), day(5), "Rent")
            add("bank", "Utilities", money(rng, 60, 120), day(10), "Electricity & internet")
            if rng.random() < 0.5:
                add("bank", "Freelance", money(rng, 150, 600), day(rng.randint(10, 25)), "Side project")
            for _ in range(rng.randint(6, 9)):
                add("card", "Groceries", money(rng, 15, 85), day(rng.randint(1, 28)))
            for _ in range(rng.randint(3, 5)):
                add("card", "Dining out", money(rng, 10, 60), day(rng.randint(1, 28)))
            for _ in range(rng.randint(4, 6)):
                add("cash", "Transport", money(rng, 2, 25), day(rng.randint(1, 28)))
            for _ in range(rng.randint(1, 3)):
                add("card", "Entertainment", money(rng, 10, 50), day(rng.randint(1, 28)))

        db.add_all(transactions)
        db.commit()
        print(f"Created demo user {DEMO_EMAIL} with {len(transactions)} transactions.")
        print(f"Log in with password: {DEMO_PASSWORD}")


if __name__ == "__main__":
    main()
