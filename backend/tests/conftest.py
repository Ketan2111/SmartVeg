"""Pytest fixtures backed by an isolated in-memory MongoDB mock."""
import os
from uuid import uuid4

os.environ.setdefault("MONGODB_URL", "mongodb://localhost:27017/smartveg_test")
os.environ.setdefault("MONGODB_DATABASE", "smartveg_test")
os.environ["MONGODB_TEST_MODE"] = "true"
os.environ["ENVIRONMENT"] = "development"
os.environ["SMTP_HOST"] = ""
os.environ["SMTP_FROM_EMAIL"] = ""
os.environ.setdefault("JWT_SECRET_KEY", "test-secret-key")

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.security import hash_password  # noqa: E402
from app.database import base  # noqa: E402
from app.database.session import SessionLocal, database, ensure_indexes  # noqa: E402
from app.main import app  # noqa: E402
from app.models.distributor import Distributor  # noqa: E402
from app.models.driver import Driver  # noqa: E402
from app.models.enums import UserRole  # noqa: E402
from app.models.facility import Facility  # noqa: E402
from app.models.market import Market  # noqa: E402
from app.models.user import User  # noqa: E402
from app.models.vehicle import Vehicle  # noqa: E402

PASSWORD = "TestPass123!"


@pytest.fixture(scope="session", autouse=True)
def setup_database():
    database.client.drop_database(database.name)
    ensure_indexes()
    db = SessionLocal()
    try:
        market = Market(name="Test Market", address="Test Road", latitude=12.97, longitude=77.59)
        db.add(market)
        db.flush()

        def make(email, role, name):
            user = User(
                name=name,
                email=email,
                phone="9000000000",
                password_hash=hash_password(PASSWORD),
                role=role,
            )
            db.add(user)
            db.flush()
            return user

        make("admin@test.dev", UserRole.ADMIN, "Admin")
        make("operator@test.dev", UserRole.FACILITY_OPERATOR, "Operator")

        distributor_user = make("dist@test.dev", UserRole.DISTRIBUTOR, "Distributor One")
        db.add(Distributor(user_id=distributor_user.id, market_id=market.id, stall_number="S-1", latitude=12.97, longitude=77.59))

        driver_user = make("driver@test.dev", UserRole.DRIVER, "Driver One")
        vehicle = Vehicle(registration_number="TEST-01", capacity_kg=500)
        db.add(vehicle)
        db.flush()
        db.add(Driver(user_id=driver_user.id, vehicle_id=vehicle.id))

        db.add(Facility(name="Test Facility", facility_type="compost", capacity=10000, address="Test", latitude=13.0, longitude=77.6))
        db.commit()
    finally:
        db.close()
    yield


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def firebase_email_tokens(monkeypatch):
    from app.api.routes import auth as auth_route

    identities = {}

    def create(email, uid=None, email_verified=False, provider="password"):
        token = f"firebase-test-token-{len(identities) + 1}"
        identities[token] = {
            "uid": uid if uid is not None else f"test-firebase-{uuid4().hex}",
            "email": email,
            "email_verified": email_verified,
            "firebase": {"sign_in_provider": provider},
        }
        return token

    monkeypatch.setattr(auth_route, "_firebase_app", lambda: object())
    monkeypatch.setattr(
        auth_route.firebase_auth,
        "verify_id_token",
        lambda token, app, clock_skew_seconds: identities[token],
    )
    return create


def _token(client: TestClient, email: str) -> str:
    response = client.post("/api/auth/login", json={"email": email, "password": PASSWORD})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def auth_header(client: TestClient, email: str) -> dict:
    return {"Authorization": f"Bearer {_token(client, email)}"}


@pytest.fixture
def admin_headers(client):
    return auth_header(client, "admin@test.dev")


@pytest.fixture
def distributor_headers(client):
    return auth_header(client, "dist@test.dev")


@pytest.fixture
def driver_headers(client):
    return auth_header(client, "driver@test.dev")


@pytest.fixture
def operator_headers(client):
    return auth_header(client, "operator@test.dev")
