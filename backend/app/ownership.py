"""Helpers that make sure a record belongs to the logged-in user.

We return 404 (not 403) for someone else's record, so the API never
reveals whether a given id exists.
"""
from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Account, Category, Transaction, User


def get_owned_account(db: Session, user: User, account_id: int) -> Account:
    account = db.scalar(select(Account).where(Account.id == account_id, Account.user_id == user.id))
    if account is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Account not found")
    return account


def get_owned_category(db: Session, user: User, category_id: int) -> Category:
    category = db.scalar(select(Category).where(Category.id == category_id, Category.user_id == user.id))
    if category is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Category not found")
    return category


def get_owned_transaction(db: Session, user: User, transaction_id: int) -> Transaction:
    # Transactions have no user_id column: ownership comes through the account.
    transaction = db.scalar(
        select(Transaction)
        .join(Account, Transaction.account_id == Account.id)
        .where(Transaction.id == transaction_id, Account.user_id == user.id)
    )
    if transaction is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Transaction not found")
    return transaction
