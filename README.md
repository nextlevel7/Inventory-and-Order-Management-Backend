# Inventory & Orders Management System (FastAPI)

## Overview
Backend service for Assignment **Inventory Items** and **Orders** built with **FastAPI** and **SQLAlchemy**.

## Setup

### Requirements
- Python 3.12+
- PostgreSQL (default config points to Postgres)

### Install
Create and activate a virtual environment, then install dependencies:

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Configure
Environment variables are loaded from `.env` (optional).

- **API Key header**: `X-API-KEY` 
- **DB URL env var**: `APP_DATABASE_URL`
- **API key env var**: `APP_API_KEY`

Defaults are defined in `app/core/config.py`.

### Run
```bash
uvicorn app.main:app --reload
```

## Authentication
All endpoints require header:

- `X-API-KEY: <>`

## API Summary

### Items
- `POST /items` create item
- `GET /items` list items (filters + pagination)
- `GET /items/{id}` get single item (adds `low_stock=true` when quantity < 5)
- `PATCH /items/{id}` update item
- `PUT /items/{id}` update item
- `DELETE /items/{id}` soft delete item (`is_active=false`)

### Orders
- `POST /orders` create order (validates items + stock, deducts stock in one transaction)
- `GET /orders/{id}` get order by id
- `GET /orders` list orders (filters + pagination)
- `POST /orders/{id}/cancel` cancel order (restocks items)

## Database / Migrations
Alembic is included under `migrations/`.

## Tests
```bash
pytest -q
```

## Author
Full Name: **SUJAN LAMICHHANE**
Email: sujanlamichhane076@gmail.com

Task Completed:Yes


