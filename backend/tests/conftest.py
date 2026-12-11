import os
import sys
from pathlib import Path

# MUST set DATABASE_URL before any app imports so SQLAlchemy uses the isolated test DB
os.environ["DATABASE_URL"] = "mysql+pymysql://root:Nithin.0987@localhost/restaurant_db_test"
os.environ["ENVIRONMENT"] = "testing"

BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from database import Base, engine, SessionLocal, get_db
from main import app
from routes.auth import create_default_users
from models import Menu


@pytest.fixture(scope="session", autouse=True)
def setup_test_database():
    """Create all tables and seed menu items in the isolated test database.
    Does NOT touch the production restaurant_db database.
    """
    Base.metadata.create_all(bind=engine)

    # Seed menu items from production database so tests have data to work with
    db = SessionLocal()
    try:
        create_default_users(db)

        # Copy menu items from production restaurant_db to test database
        from sqlalchemy import create_engine as sa_create_engine
        prod_engine = sa_create_engine(
            "mysql+pymysql://root:Nithin.0987@localhost/restaurant_db",
            pool_pre_ping=True,
        )
        prod_session = Session(bind=prod_engine)
        try:
            menu_items = prod_session.query(Menu).all()
            for item in menu_items:
                existing = db.query(Menu).filter(Menu.id == item.id).first()
                if not existing:
                    new_item = Menu(
                        name=item.name,
                        category=item.category,
                        price=item.price,
                        available=item.available,
                        image_url=item.image_url,
                        description=item.description,
                        is_vegetarian=item.is_vegetarian,
                        is_featured=item.is_featured,
                        spice_level=item.spice_level,
                        prep_time=item.prep_time,
                    )
                    db.add(new_item)
            db.commit()
        finally:
            prod_session.close()
    finally:
        db.close()
    yield


@pytest.fixture(scope="session")
def admin_token():
    """Get an admin JWT token (session-scoped to avoid rate limiting)."""
    from fastapi.testclient import TestClient
    test_client = TestClient(app)
    resp = test_client.post("/auth/login", json={
        "email": "admin@gmail.com",
        "password": "password123"
    })
    if resp.status_code == 429:
        pytest.skip("Rate limited during test setup")
    assert resp.status_code == 200, f"Admin login failed: {resp.text}"
    return resp.json()["token"]


@pytest.fixture(scope="session")
def customer_token():
    """Get a customer JWT token (session-scoped to avoid rate limiting)."""
    from fastapi.testclient import TestClient
    test_client = TestClient(app)
    resp = test_client.post("/auth/login", json={
        "email": "customer@gmail.com",
        "password": "password123"
    })
    if resp.status_code == 429:
        pytest.skip("Rate limited during test setup")
    assert resp.status_code == 200, f"Customer login failed: {resp.text}"
    return resp.json()["token"]


@pytest.fixture
def db_session():
    """Provide a transactional scope for each test.
    All changes are rolled back after the test completes.
    """
    connection = engine.connect()
    transaction = connection.begin()
    session = SessionLocal(bind=connection)
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db_session):
    """Create a TestClient that uses the isolated test database session."""
    def override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def admin_headers(admin_token):
    return {"Authorization": f"Bearer {admin_token}"}


@pytest.fixture
def customer_headers(customer_token):
    return {"Authorization": f"Bearer {customer_token}"}
