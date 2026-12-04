from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Category, CategoryType, Transaction, User
from app.ownership import get_owned_category
from app.schemas import CategoryCreate, CategoryOut, CategoryUpdate

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryOut])
def list_categories(
    type: CategoryType | None = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    stmt = select(Category).where(Category.user_id == user.id)
    if type is not None:
        stmt = stmt.where(Category.type == type)
    return db.scalars(stmt.order_by(Category.name)).all()


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(data: CategoryCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    duplicate = db.scalar(
        select(Category).where(
            Category.user_id == user.id, Category.name == data.name, Category.type == data.type
        )
    )
    if duplicate:
        raise HTTPException(status.HTTP_409_CONFLICT, "Category already exists")
    category = Category(user_id=user.id, name=data.name, type=data.type)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.patch("/{category_id}", response_model=CategoryOut)
def rename_category(
    category_id: int,
    data: CategoryUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    category = get_owned_category(db, user, category_id)
    duplicate = db.scalar(
        select(Category).where(
            Category.user_id == user.id,
            Category.name == data.name,
            Category.type == category.type,
            Category.id != category.id,
        )
    )
    if duplicate:
        raise HTTPException(status.HTTP_409_CONFLICT, "Category already exists")
    category.name = data.name
    db.commit()
    db.refresh(category)
    return category


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(category_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    category = get_owned_category(db, user, category_id)
    in_use = db.scalar(select(Transaction.id).where(Transaction.category_id == category.id).limit(1))
    if in_use is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Category has transactions; reassign or delete them first")
    db.delete(category)
    db.commit()
