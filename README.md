# Finance Dashboard

Track income and expenses, then view summaries and charts.
Stack: FastAPI, PostgreSQL, SQLAlchemy, Alembic, React (coming), Docker Compose.

## Run it

    docker compose up --build

API docs: http://localhost:8000/docs
Health check: http://localhost:8000/health

## Create the database tables

    docker compose exec api alembic revision --autogenerate -m "initial tables"
    docker compose exec api alembic upgrade head

## Database design

(Coming soon)

## Roadmap

- [x] Project setup, models, migrations
- [ ] Auth (JWT)
- [ ] Transaction CRUD with filters and pagination
- [ ] Report endpoints (monthly summary, by category)
- [ ] CSV import
- [ ] React frontend
