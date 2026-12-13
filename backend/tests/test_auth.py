"""Authentication and access-control tests."""

from app.seed import (
    ADMIN_DEMO_PASSWORD,
    DEMO_PASSWORD,
    FACILITY_OPERATOR_DEMO_PASSWORD,
    seed,
)


def test_register_distributor_success(client, firebase_email_tokens):
    email = "newdist@test.dev"
    response = client.post(
        "/api/auth/register",
        json={
            "id_token": firebase_email_tokens(email),
            "name": "New Distributor",
            "email": email,
            "phone": "9111111111",
            "password": "Secret123!",
            "confirm_password": "Secret123!",
            "role": "distributor",
            "stall_number": "S-99",
        },
    )
    assert response.status_code == 201, response.text
    assert response.json()["role"] == "distributor"


def test_register_distributor_with_market(client, firebase_email_tokens):
    markets_response = client.get("/api/markets")
    assert markets_response.status_code == 200, markets_response.text
    market_id = markets_response.json()[0]["id"]

    response = client.post(
        "/api/auth/register",
        json={
            "id_token": firebase_email_tokens("marketdist@test.dev"),
            "name": "Market Distributor",
            "email": "marketdist@test.dev",
            "phone": "9111111112",
            "password": "Secret123!",
            "confirm_password": "Secret123!",
            "role": "distributor",
            "stall_number": "S-100",
            "market_id": market_id,
        },
    )
    assert response.status_code == 201, response.text
    assert response.json()["role"] == "distributor"


def test_register_distributor_rejects_unknown_market(client, firebase_email_tokens):
    response = client.post(
        "/api/auth/register",
        json={
            "id_token": firebase_email_tokens("unknownmarket@test.dev"),
            "name": "Unknown Market Distributor",
            "email": "unknownmarket@test.dev",
            "phone": "9111111113",
            "password": "Secret123!",
            "confirm_password": "Secret123!",
            "role": "distributor",
            "stall_number": "S-101",
            "market_id": 999999,
        },
    )

    assert response.status_code == 422
    assert response.json()["detail"] == "Selected market does not exist"


def test_list_markets_is_public(client):
    response = client.get("/api/markets")

    assert response.status_code == 200
    assert "Test Market" in {market["name"] for market in response.json()}


def test_register_admin_role_forbidden(client, firebase_email_tokens):
    response = client.post(
        "/api/auth/register",
        json={
            "id_token": firebase_email_tokens("sneaky@test.dev"),
            "name": "Sneaky Admin",
            "email": "sneaky@test.dev",
            "phone": "9222222222",
            "password": "Secret123!",
            "confirm_password": "Secret123!",
            "role": "admin",
        },
    )
    assert response.status_code == 403


def test_register_password_mismatch(client, firebase_email_tokens):
    response = client.post(
        "/api/auth/register",
        json={
            "id_token": firebase_email_tokens("mismatch@test.dev"),
            "name": "Mismatch",
            "email": "mismatch@test.dev",
            "phone": "9333333333",
            "password": "Secret123!",
            "confirm_password": "Different123!",
            "role": "distributor",
            "stall_number": "S-1",
        },
    )
    assert response.status_code == 422


def test_login_invalid_password(client):
    response = client.post(
        "/api/auth/login", json={"email": "admin@test.dev", "password": "wrong"}
    )
    assert response.status_code == 401


def test_registered_driver_can_sign_in(client, firebase_email_tokens):
    email = "newdriver@test.dev"
    uid = "new-driver-firebase-uid"
    registration = client.post(
        "/api/auth/register",
        json={
            "id_token": firebase_email_tokens(email, uid=uid),
            "name": "New Driver",
            "email": email,
            "phone": "9444444444",
            "password": "Secret123!",
            "confirm_password": "Secret123!",
            "role": "driver",
        },
    )
    assert registration.status_code == 201, registration.text

    verified_token = firebase_email_tokens(email, uid=uid, email_verified=True)
    confirmation = client.post(
        "/api/auth/firebase/email/verify", json={"id_token": verified_token}
    )
    assert confirmation.status_code == 200

    login = client.post(
        "/api/auth/login",
        json={"email": email, "password": "Secret123!"},
    )
    assert login.status_code == 200, login.text
    assert login.json()["access_token"]


def test_demo_accounts_can_sign_in_when_database_has_users(client):
    seed()

    demo_accounts = {
        "admin@smartveg.dev": ADMIN_DEMO_PASSWORD,
        "distributor1@smartveg.dev": DEMO_PASSWORD,
        "driver1@smartveg.dev": DEMO_PASSWORD,
        "operator1@smartveg.dev": FACILITY_OPERATOR_DEMO_PASSWORD,
        "operator2@smartveg.dev": FACILITY_OPERATOR_DEMO_PASSWORD,
    }
    for email, password in demo_accounts.items():
        response = client.post(
            "/api/auth/login",
            json={"email": email, "password": password},
        )
        assert response.status_code == 200, f"{email}: {response.text}"
        assert response.json()["access_token"]


def test_seed_creates_74_demo_accounts_with_mixed_roles(client):
    from app.database.session import SessionLocal
    from app.models.enums import UserRole
    from app.models.user import User

    seed()
    db = SessionLocal()
    try:
        demo_users = [
            user
            for user in db.query(User).all()
            if user.email.endswith("@smartveg.dev")
        ]
    finally:
        db.close()

    assert len(demo_users) == 74
    assert {
        role: sum(user.role == role for user in demo_users)
        for role in UserRole
    } == {
        UserRole.ADMIN: 1,
        UserRole.DISTRIBUTOR: 40,
        UserRole.DRIVER: 20,
        UserRole.FACILITY_OPERATOR: 13,
    }


def test_seed_refuses_non_development_environment(monkeypatch):
    import pytest
    from app import seed as seed_module

    monkeypatch.setattr(seed_module.settings, "ENVIRONMENT", "production")

    with pytest.raises(RuntimeError, match="only be seeded in development"):
        seed()


def test_seed_repairs_existing_demo_account_credentials(client):
    from app.database.session import SessionLocal
    from app.models.enums import UserRole
    from app.models.user import User
    from app.core.security import hash_password

    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.email == "admin@smartveg.dev").first()
        if admin is None:
            admin = User(
                name="System Administrator",
                email="admin@smartveg.dev",
                phone="9000000001",
                password_hash=hash_password("OldPassword123!"),
                role=UserRole.ADMIN,
            )
            db.add(admin)
            db.flush()
        admin.password_hash = hash_password("OldPassword123!")
        admin.is_active = False
        admin.is_verified = False
        db.commit()
    finally:
        db.close()

    seed()

    response = client.post(
        "/api/auth/login",
        json={"email": "admin@smartveg.dev", "password": ADMIN_DEMO_PASSWORD},
    )
    assert response.status_code == 200, response.text


def test_me_requires_token(client):
    assert client.get("/api/auth/me").status_code == 401


def test_cors_allows_localhost_and_loopback_frontend(client):
    for origin in ("http://localhost:3000", "http://127.0.0.1:3000"):
        response = client.options(
            "/api/auth/login",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "content-type",
            },
        )
        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] == origin


def test_me_returns_current_user(client, admin_headers):
    response = client.get("/api/auth/me", headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["role"] == "admin"


def test_refresh_token(client):
    login = client.post(
        "/api/auth/login", json={"email": "admin@test.dev", "password": "TestPass123!"}
    )
    refresh_token = login.json()["refresh_token"]
    response = client.post("/api/auth/refresh", json={"refresh_token": refresh_token})
    assert response.status_code == 200
    assert "access_token" in response.json()
