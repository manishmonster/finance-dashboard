from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.csv_import import parse_csv
from app.database import get_db
from app.deps import get_current_user
from app.models import Category, Transaction, User
from app.ownership import get_owned_account

router = APIRouter(prefix="/transactions", tags=["transactions"])

MAX_FILE_BYTES = 1_000_000  # 1 MB
MAX_ERRORS_SHOWN = 50


class ImportResult(BaseModel):
    imported: int
    categories_created: int


@router.post("/import", response_model=ImportResult, status_code=status.HTTP_201_CREATED)
def import_transactions(
    account_id: int = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Import a CSV into one account. All-or-nothing: if any row is invalid, nothing is saved."""
    account = get_owned_account(db, user, account_id)

    content = file.file.read(MAX_FILE_BYTES + 1)
    if len(content) > MAX_FILE_BYTES:
        raise HTTPException(413, "File too large (max 1 MB)")

    try:
        rows, errors = parse_csv(content)
    except ValueError as exc:
        raise HTTPException(422, str(exc))
    if errors:
        raise HTTPException(
            422,
            detail={
                "message": f"{len(errors)} invalid row(s); nothing was imported",
                "errors": [{"row": e.row, "message": e.message} for e in errors[:MAX_ERRORS_SHOWN]],
            },
        )
    if not rows:
        raise HTTPException(422, "File has no data rows")

    try:
        # Match existing categories by name (case-insensitive) and type; create the rest.
        existing = {
            (c.name.lower(), c.type): c for c in db.scalars(select(Category).where(Category.user_id == user.id))
        }
        created = 0
        transactions = []
        for row in rows:
            key = (row.category.lower(), row.type)
            category = existing.get(key)
            if category is None:
                category = Category(user_id=user.id, name=row.category, type=row.type)
                db.add(category)
                db.flush()  # assigns category.id
                existing[key] = category
                created += 1
            transactions.append(
                Transaction(
                    account_id=account.id,
                    category_id=category.id,
                    amount=row.amount,
                    date=row.date,
                    note=row.note,
                )
            )
        db.add_all(transactions)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return ImportResult(imported=len(rows), categories_created=created)
