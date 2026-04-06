# Finance Dashboard Backend

Small FastAPI backend for a finance dashboard assessment. The project supports role-based access, financial record management, dashboard summary APIs, validation, and SQLite persistence.

## Tech Stack

- FastAPI
- SQLAlchemy
- Pydantic
- SQLite
- JWT authentication
- Pytest for API tests

## Features

- User management with `viewer`, `analyst`, and `admin` roles
- Active/inactive user status enforcement
- JWT login flow
- Record create, list, retrieve, update, and delete APIs
- Record filtering by `type`, `category`, `start_date`, and `end_date`
- Dashboard summary, category totals, monthly trends, and recent activity APIs
- Structured validation and consistent error responses
- Focused integration-style test suite

## Role Behavior

| Role | Access |
| --- | --- |
| `viewer` | Can read `/dashboard/summary` and `/dashboard/recent` |
| `analyst` | Viewer access plus `/records`, `/records/{id}`, `/dashboard/categories`, `/dashboard/trends` |
| `admin` | Full record management and user management |

Protected requests always reload the user from the database using the `user_id` in the JWT. That means role or status changes take effect immediately, even for previously issued tokens.

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy the environment template and export it into your shell:

```bash
cp .env.example .env
set -a
source .env
set +a
```

4. Start the API:

```bash
uvicorn app.main:app --reload
```

The default database is SQLite at `./dev.db`. Tables are created automatically at startup.

## Environment Variables

- `SECRET_KEY`: JWT signing secret
- `JWT_ALGORITHM`: JWT signing algorithm, default `HS256`
- `ACCESS_TOKEN_EXPIRE_MINUTES`: access token lifetime in minutes
- `DATABASE_URL`: database connection string, default `sqlite:///./dev.db`

## API Overview

### Authentication

- `POST /auth/login`
  - Accepts email and password
  - Returns a bearer token
  - Rejects inactive users with `403`

### Users

- `POST /users/`
  - Admin only
  - Creates a user
- `GET /users/`
  - Admin only
  - Lists users
- `PATCH /users/{user_id}`
  - Admin only
  - Partial update for `name`, `email`, `password`, `role`, `is_active`

### Records

- `POST /records/`
  - Admin only
  - Creates a financial record
- `GET /records/`
  - Analyst or admin
  - Supports filters: `type`, `category`, `start_date`, `end_date`
- `GET /records/{record_id}`
  - Analyst or admin
  - Returns one record
- `PUT /records/{record_id}`
  - Admin only
  - Partial update for `amount`, `type`, `category`, `date`, `notes`
- `DELETE /records/{record_id}`
  - Admin only
  - Deletes a record

### Dashboard

- `GET /dashboard/summary`
  - Viewer, analyst, admin
  - Returns total income, total expense, and net balance
- `GET /dashboard/categories`
  - Analyst or admin
  - Returns category totals
- `GET /dashboard/trends`
  - Analyst or admin
  - Returns monthly totals
- `GET /dashboard/recent`
  - Viewer, analyst, admin
  - Returns the 5 most recent records

Interactive API docs are available at:

- `/docs`
- `/redoc`

## Validation and Error Handling

- `401` for missing or invalid tokens
- `403` for inactive users or forbidden actions
- `404` for missing users or records
- `409` for duplicate email conflicts
- `422` for request validation errors, unknown update fields, or malformed payloads
- `500` for unexpected server errors

## Running Tests

```bash
python -m pytest
```

The tests use an isolated SQLite database and cover:

- login success and failure cases
- inactive user enforcement
- role-based access control
- role/status changes taking effect on old tokens
- duplicate email conflicts
- schema validation for create and update flows
- record CRUD and filtering
- dashboard aggregation endpoints

## Assumptions and Tradeoffs

- The system is intentionally single-tenant and dashboard analytics are global across all records.
- SQLite and startup-time table creation are used for simplicity instead of migrations.
- Pagination, search, soft delete, and rate limiting are intentionally left out to keep the submission assessment-focused.
- Passwords are hashed with Passlib using `pbkdf2_sha256` to keep the implementation stable in the current Python environment.
