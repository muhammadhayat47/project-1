"""
Shared pytest fixtures: an isolated in-memory SQLite DB per test session,
and a TestClient wired to use it instead of the real careernova.db file.
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from app.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="session", autouse=True)
def _create_tables():
    from app.models import db_models  # noqa: F401  (register tables on Base.metadata)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def _override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = _override_get_db


@pytest.fixture(autouse=True)
def _no_network_for_job_feeds(monkeypatch):
    """Tests must not depend on Remotive/Arbeitnow being reachable: make the open job
    feeds fail so the app falls back to the demo feed. Tests of the feed code itself
    patch `_get_json` again with sample payloads."""
    from app.services import job_service, live_data

    def _offline(*args, **kwargs):
        raise RuntimeError("network disabled in tests")

    def _forget_job_feeds():
        with live_data._lock:  # leave the World Bank / FX cache alone
            for key in [k for k in live_data._cache if k.startswith("feed:")]:
                del live_data._cache[key]

    _forget_job_feeds()
    monkeypatch.setattr(job_service, "_get_json", _offline)
    yield
    _forget_job_feeds()


@pytest.fixture(autouse=True)
def _demo_data_on_by_default(monkeypatch):
    """The app ships with DEMO_DATA_ENABLED off (real data only). The older tests exercise the
    built-in sample data, so it is on here; tests of the real-data behaviour switch it off."""
    from app.config import get_settings

    monkeypatch.setattr(get_settings(), "DEMO_DATA_ENABLED", True)


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def auth_headers(client):
    """Registers a fresh user and returns Authorization headers for it."""
    email = "pytest.user@careernova.test"
    client.post(
        "/api/auth/register",
        json={"full_name": "Pytest User", "email": email, "password": "testpass123"},
    )
    res = client.post("/api/auth/login", json={"email": email, "password": "testpass123"})
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
