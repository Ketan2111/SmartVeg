from app.api.routes import auth as auth_route


def test_firebase_google_sign_in_requires_server_credentials(client, monkeypatch):
    monkeypatch.setattr(auth_route.settings, "FIREBASE_PROJECT_ID", "")
    monkeypatch.setattr(auth_route.settings, "FIREBASE_SERVICE_ACCOUNT_JSON", "")

    response = client.post(
        "/api/auth/firebase/google",
        json={"id_token": "firebase-id-token"},
    )

    assert response.status_code == 503
    assert "not configured" in response.json()["detail"]


def test_firebase_google_sign_in_uses_verified_identity(client, monkeypatch):
    monkeypatch.setattr(auth_route, "_firebase_app", lambda: object())
    monkeypatch.setattr(
        auth_route.firebase_auth,
        "verify_id_token",
        lambda token, app, clock_skew_seconds: {
            "email": "admin@test.dev",
            "email_verified": True,
            "name": "Admin",
            "firebase": {"sign_in_provider": "google.com"},
        },
    )

    response = client.post(
        "/api/auth/firebase/google",
        json={"id_token": "firebase-id-token"},
    )

    assert response.status_code == 200
    assert response.json()["access_token"]
    assert response.json()["refresh_token"]


def test_firebase_google_sign_in_rejects_unverified_or_non_google_identity(
    client, monkeypatch
):
    monkeypatch.setattr(auth_route, "_firebase_app", lambda: object())
    monkeypatch.setattr(
        auth_route.firebase_auth,
        "verify_id_token",
        lambda token, app, clock_skew_seconds: {
            "email": "admin@test.dev",
            "email_verified": False,
            "firebase": {"sign_in_provider": "password"},
        },
    )

    response = client.post(
        "/api/auth/firebase/google",
        json={"id_token": "firebase-id-token"},
    )

    assert response.status_code == 401
