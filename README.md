# Finance Dashboard

![Tests](https://github.com/manishmonster/finance-dashboard/actions/workflows/tests.yml/badge.svg)

A personal finance tracker. A FastAPI + PostgreSQL backend records income and expenses and produces SQL-driven reports, and a React web app lets you browse, filter and add transactions and see charts of where the money goes.

**Live demo:** https://financedemo.manishtwayana.com.np
Log in with `demo@example.com` / `demo-password-123`. The demo data is reset every night and new registrations are turned off.

## Screenshots

![Dashboard with monthly chart and spending by category](docs/screenshots/dashboard.png)

![Transactions table with filters](docs/screenshots/transactions.png)

![API documentation (Swagger)](docs/screenshots/api-docs.png)

![Mobile view of Dashboard](docs/screenshots/mobilepreview.png)

## Tech stack

- **Backend:** Python 3.12, FastAPI, PostgreSQL 16, SQLAlchemy 2.0, Alembic, JWT auth (bcrypt), pytest
- **Frontend:** React 18, Vite, React Router, Recharts
- **Tooling:** Docker Compose (development and production setups), GitHub Actions (tests and build on every push), Nginx, Cloudflare Tunnel

## Features

- Register and log in with JWT; every API endpoint except `/health` requires a token
- Accounts (cash, bank, card), categories (income or expense), and transactions
- Users can only ever see and change their own data
- Transaction list with filters (account, category, date range) and pagination
- Reports written in SQL (`GROUP BY`, `SUM`, `CASE`): monthly income vs expenses, and spending by category with percentage share
- CSV import with row-by-row validation (all-or-nothing)
- React app with:
  - login and registration, protected routes
  - dashboard with summary cards, a monthly income vs expenses bar chart, a spending-by-category donut chart, and a date range filter with presets
  - transactions table with filters and pagination, plus add and delete
- Option to disable public registration for a public demo
- Seed script that fills the database with realistic demo data
- Production setup with nightly database backups

## Getting started (development)

You need Docker and Docker Compose.

```bash
cp .env.example .env        # then edit .env and set real values
docker compose up --build
```

Generate a value for `SECRET_KEY` with `openssl rand -hex 32`.

This starts three services: the database, the API (with auto-reload), and the React dev server. The first start takes a little longer because the frontend installs its packages.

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

### Configuration

| Variable | Purpose | Default |
| --- | --- | --- |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Database credentials | `finance` (development only) |
| `SECRET_KEY` | Signs the JWT tokens | none; required in production |
| `ALLOW_REGISTRATION` | `false` stops anyone creating new accounts | `true` |

## Running the tests

```bash
docker compose exec api pytest
```

The tests cover authentication, CRUD, user isolation (one user can't access another's data), the reports, CSV import, and the registration switch. GitHub Actions runs them against a real PostgreSQL service on every push, and also checks that the frontend builds.

## Project structure

```
backend/                  FastAPI app, models, migrations, tests
frontend/                 React app (Vite); Dockerfile + nginx.conf for production
docs/                     Deployment guide and screenshots
scripts/                  Database backup script
.github/workflows/        CI: backend tests and frontend build
docker-compose.yml        Development setup
docker-compose.prod.yml   Production setup
```

## API overview

Full details and examples are in the interactive docs at `/docs`.

| Area | Endpoints |
| --- | --- |
| Auth | `POST /auth/register`, `POST /auth/login`, `GET /auth/me` |
| Accounts | `GET /accounts`, `POST /accounts`, `GET/PATCH/DELETE /accounts/{id}` |
| Categories | `GET /categories` (optional `?type=`), `POST /categories`, `PATCH/DELETE /categories/{id}` |
| Transactions | `GET /transactions` (filters + pagination), `POST /transactions`, `GET/PATCH/DELETE /transactions/{id}` |
| Import | `POST /transactions/import` (CSV file + `account_id`) |
| Reports | `GET /reports/monthly-summary`, `GET /reports/by-category` |

Transaction list parameters: `account_id`, `category_id`, `date_from`, `date_to`, `limit` (1 to 100, default 20), `offset`.
Report parameters: `date_from` and `date_to`; the category report also takes `type` (`expense` by default, or `income`).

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

## Design decisions

- **Amounts are always positive.** Whether a transaction is income or an expense comes from its category's type, so there is a single source of truth.
- **Ownership goes through the account.** Transactions have no `user_id` column. The owner is found by joining to the account, which avoids storing the same fact twice.
- **Other users' records return 404, not 403**, so the API never reveals whether an id exists.
- **A category that has transactions can't be deleted, and its type can't change**, so past reports don't silently change.
- **Money is stored as `NUMERIC(12,2)`**, not floating point, to avoid rounding errors. The frontend sends amounts as text and adds up totals in whole cents.
- **CSV import is all-or-nothing.** The whole file is validated first and saved in one database transaction.
- **Reports are written in SQL**, so aggregation happens in the database rather than in Python.
- **One origin for the browser.** In development the Vite proxy forwards `/api` to the backend, and in production Nginx does the same, so no CORS configuration is needed.
- **The login token is kept in `localStorage`**, which is fine for a portfolio project. A production app would normally use an httpOnly cookie.

## Deployment

The live demo runs on a self-hosted Linux server. Three containers (PostgreSQL, FastAPI, and Nginx serving the React build) start from `docker-compose.prod.yml`. A reverse proxy routes the hostname to them, and a Cloudflare Tunnel connects it to the internet, so no router ports are opened.

```
Browser ──HTTPS──> Cloudflare ──Tunnel──> Nginx reverse proxy ──> demo web container (Nginx)
                                                                    ├─ /       React build
                                                                    └─ /api/   FastAPI ──> PostgreSQL
```

- Public registration is disabled and the demo data is reset every night
- The database has no published port; the database is backed up daily and the last 7 days are kept
- Step-by-step instructions, cron jobs and troubleshooting are in [docs/deployment.md](docs/deployment.md)

## Roadmap

- [x] Project setup, models, migrations
- [x] Authentication (JWT)
- [x] Accounts, categories, transactions (CRUD, filters, pagination)
- [x] Reports (monthly summary, spending by category)
- [x] CSV import
- [x] Seed script with demo data
- [x] React frontend: login, transactions table, add and delete
- [x] Dashboard with charts and date range filter
- [x] Continuous integration (GitHub Actions)
- [x] Live demo with backups

Possible next steps:

- [ ] Show months with no transactions as zero in the monthly report
- [ ] Create and edit accounts and categories in the web app
- [ ] Migrate the frontend to TypeScript