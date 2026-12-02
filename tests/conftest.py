"""Pytest fixtures: test database, HTTP client, auth tokens."""

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.deps import get_db
from app.db.base import Base
from app.main import app
from app.core.security import hash_password
from app.models.user import User


TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg2://craft:craft@db_test:5432/craft_test",
)


@pytest.fixture(scope="session")
def engine():
    """Create a dedicated test engine and schema once per session."""
    eng = create_engine(TEST_DATABASE_URL, pool_pre_ping=True)
    Base.metadata.drop_all(eng)
    Base.metadata.create_all(eng)
    yield eng
    Base.metadata.drop_all(eng)
    eng.dispose()


@pytest.fixture()
def db_session(engine):
    """Provide a clean database session per test (tables truncated)."""
    Session = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    session = Session()
    try:
        # Clean tables between tests to keep them independent.
        for table in reversed(Base.metadata.sorted_tables):
            session.execute(table.delete())
        session.commit()
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db_session):
    """FastAPI TestClient with the test DB session injected."""

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def admin_user(db_session) -> User:
    """Create an admin user for RBAC tests."""
    user = User(
        full_name="Admin",
        email="admin@example.com",
        password_hash=hash_password("admin12345"),
        role="сотрудник соцучреждения",
        org_name="HQ",
        is_admin=True,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def specialist_user(db_session) -> User:
    """Create a non-admin specialist user."""
    user = User(
        full_name="Specialist",
        email="spec@example.com",
        password_hash=hash_password("spec12345"),
        role="педагог",
        org_name="School",
        is_admin=False,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def admin_token(client, admin_user) -> str:
    """Login as admin and return the access token."""
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "admin@example.com", "password": "admin12345"},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


@pytest.fixture()
def specialist_token(client, specialist_user) -> str:
    """Login as specialist and return the access token."""
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "spec@example.com", "password": "spec12345"},
    )
    assert resp.status_code == 200, resp.text
    return resp.json()["access_token"]


@pytest.fixture()
def auth_headers(admin_token) -> dict:
    """Authorization headers for the admin."""
    return {"Authorization": f"Bearer {admin_token}"}
