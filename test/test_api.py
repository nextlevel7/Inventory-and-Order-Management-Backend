import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from sqlalchemy.orm import sessionmaker

from app.api.deps import get_db
from app.core.config import settings
from app.core.database import Base
from app.models import item as _item_model  
from app.models import order as _order_model  
from app.models import order_item as _order_item_model  


@pytest.fixture()
def client():
    # ensure app import doesn't try to touch the real DB.
    os.environ["APP_AUTO_CREATE_TABLES"] = "0"

    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    # avoid Postgres side-effects
    from app.main import create_app

    app = create_app()

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


def _headers():
    return {"X-API-KEY": settings.API_KEY}


def test_create_item(client: TestClient):
    res = client.post(
        "/items",
        json={"name": "Wireless Mouse", "price": 1499.0, "quantity": 25},
        headers=_headers(),
    )
    assert res.status_code == 200, res.text
    body = res.json()
    assert body["name"] == "Wireless Mouse"
    assert body["quantity"] == 25
    assert body["is_active"] is True


def test_create_order_insufficient_stock(client: TestClient):
    # create item with low stock
    item_res = client.post(
        "/items",
        json={"name": "USB Cable", "price": 199.0, "quantity": 2},
        headers=_headers(),
    )
    item_id = item_res.json()["id"]

    # attempt to order more than available
    order_res = client.post(
        "/orders",
        json={"customer_name": "John Doe", "items": [{"item_id": item_id, "quantity": 3}]},
        headers=_headers(),
    )
    assert order_res.status_code == 400
    assert "Insufficient stock" in order_res.json()["detail"]

