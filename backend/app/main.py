from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers import accounts, auth, categories, imports, reports, transactions

app = FastAPI(title="Finance Dashboard API")
app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(categories.router)
app.include_router(imports.router)  # before transactions, so /transactions/import is matched first
app.include_router(transactions.router)
app.include_router(reports.router)


@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok"}
