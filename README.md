# Finance Dashboard

Track income and expenses, then view summaries and charts.
The backend is a REST API for recording income and expenses, with monthly and per-category reports and CSV import. A React web app to log in, browse, filter, add and delete transactions. Charts are next (see the roadmap).

## Tech stack

- **Backend:** Python 3.12, FastAPI, PostgreSQL 16, SQLAlchemy 2.0, Alembic, JWT auth (bcrypt), pytest
- **Frontend:** React 18, Vite, React Router
- **Tooling:** Docker Compose (one command starts the database, API and frontend)

## Features

- Register and log in with JWT; every endpoint except `/health` requires a token
- Accounts (cash, bank, card), categories (income or expense), and transactions
- Users can only ever see and change their own data
- Transaction list with filters (account, category, date range) and pagination
- Reports written in SQL (`GROUP BY`, `SUM`, `CASE`):
  - monthly income vs expenses
  - spending by category with percentage share
- CSV import with row-by-row validation (all-or-nothing)
- React app: login and registration, protected routes, transactions table with filters and pagination, add and delete transactions
- Seed script that fills the database with realistic demo data

## Getting started

You need Docker and Docker Compose.

```bash
cp .env.example .env        # then edit .env and set real values
docker compose up --build
```

Generate a value for `SECRET_KEY` with `openssl rand -hex 32`.

This starts three services: the database, the API, and the React app. The first start takes a little longer because the frontend installs its packages.

In a second terminal, create the tables and (optionally) load demo data:

```bash
docker compose exec api alembic upgrade head
docker compose exec api python -m app.seed
```

| What | Where |
| --- | --- |
| Web app | http://localhost:5173 |
| API docs (Swagger) | http://localhost:8000/docs |
| Health check | http://localhost:8000/health |

Demo login after seeding: `demo@example.com` / `demo-password-123`

## Running the tests

```bash
docker compose exec api pytest
```

The tests cover authentication, CRUD, user isolation (one user can't access another's data), the reports, and CSV import.

## Project structure

```
backend/      FastAPI app, models, migrations, tests
frontend/     React app (Vite)
docker-compose.yml
```

## API overview

Full details and request/response examples are in the interactive docs at `/docs`.

| Area | Endpoints |
| --- | --- |
| Auth | `POST /auth/register`, `POST /auth/login`, `GET /auth/me` |
| Accounts | `GET /accounts`, `POST /accounts`, `GET/PATCH/DELETE /accounts/{id}` |
| Categories | `GET /categories` (optional `?type=`), `POST /categories`, `PATCH/DELETE /categories/{id}` |
| Transactions | `GET /transactions` (filters + pagination), `POST /transactions`, `GET/PATCH/DELETE /transactions/{id}` |
| Import | `POST /transactions/import` (CSV file + `account_id`) |
| Reports | `GET /reports/monthly-summary`, `GET /reports/by-category` |

Transaction list parameters: `account_id`, `category_id`, `date_from`, `date_to`, `limit` (1 to 100, default 20), `offset`.

## CSV import format

The first row must be a header. Columns can be in any order.

```csv
date,type,category,amount,note
2026-03-01,expense,Groceries,45.20,weekly shop
2026-03-02,income,Salary,2500.00,
```

- `date` is `YYYY-MM-DD`; `type` is `income` or `expense`
- `amount` is positive with at most 2 decimal places
- Categories are matched by name (ignoring upper/lower case) and created if they don't exist
- If any row is invalid, **nothing is imported**, and the response lists the row numbers and problems

## Database design

```mermaid
erDiagram
    USERS ||--o{ ACCOUNTS : owns
    USERS ||--o{ CATEGORIES : owns
    ACCOUNTS ||--o{ TRANSACTIONS : contains
    CATEGORIES ||--o{ TRANSACTIONS : classifies

    USERS {
        int id PK
        string email UK
        string password_hash
        datetime created_at
    }
    ACCOUNTS {
        int id PK
        int user_id FK
        string name
        enum type
    }
    CATEGORIES {
        int id PK
        int user_id FK
        string name
        enum type
    }
    TRANSACTIONS {
        int id PK
        int account_id FK
        int category_id FK
        decimal amount
        date date
        string note
    }
```
**Live demo:** https://financedemo.manishtwayana.com.np (login: `demo@example.com` / `demo-password-123`)

## Screenshots

![Dashboard with monthly chart and spending by category](docs/screenshots/dashboard.png)

![Transactions table with filters](docs/screenshots/transactions.png)

![API documentation (Swagger)](docs/screenshots/api-docs.png)

![Mobile view of Dashboard](docs/screenshots/mobilepreview.png)

## Roadmap

- [x] Project setup, models, migrations
- [x] Authentication (JWT)
- [x] Accounts, categories, transactions (CRUD, filters, pagination)
- [x] Reports (monthly summary, spending by category)
- [x] CSV import
- [x] Seed script with demo data
- [x] React frontend: login, transactions table, add and delete
- [x] Dashboard with charts
- [ ] Deploy a live demo
