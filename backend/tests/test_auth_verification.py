"""Tests for Firebase email-link verification."""


def _registration_payload(email, id_token, role="distributor"):
    return {
        "id_token": id_token,
        "name": "Firebase User",
        "email": email,
        "phone": "9000000011",
        "password": "TestPass123!",
        "confirm_password": "TestPass123!",
        "role": role,
        "stall_number": "F-1" if role == "distributor" else None,
    }


def test_firebase_verification_updates_profile_and_allows_login(
    client, firebase_email_tokens
):
    email = "firebase-user@test.dev"
    uid = "verified-firebase-user"
    unverified_token = firebase_email_tokens(email, uid=uid)
    registration = client.post(
        "/api/auth/register",
        json=_registration_payload(email, unverified_token),
    )
    assert registration.status_code == 201, registration.text
    assert registration.json()["phone"] == "9000000011"
    assert registration.json()["role"] == "distributor"

    login = client.post(
        "/api/auth/login", json={"email": email, "password": "TestPass123!"}
    )
    assert login.status_code == 403

    not_verified = client.post(
        "/api/auth/firebase/email/verify", json={"id_token": unverified_token}
    )
    assert not_verified.status_code == 403

    verified_token = firebase_email_tokens(
        email, uid=uid, email_verified=True
    )
    verification = client.post(
        "/api/auth/firebase/email/verify", json={"id_token": verified_token}
    )
    assert verification.status_code == 200, verification.text

    login = client.post(
        "/api/auth/login", json={"email": email, "password": "TestPass123!"}
    )
    assert login.status_code == 200, login.text
    profile = client.get(
        "/api/auth/me",
        headers={"Authorization": f"Bearer {login.json()['access_token']}"},
    )
    assert profile.status_code == 200
    assert profile.json()["phone"] == "9000000011"
    assert profile.json()["role"] == "distributor"


def test_registration_rejects_mismatched_firebase_email(client, firebase_email_tokens):
    token = firebase_email_tokens("different@test.dev", uid="different-user")
    response = client.post(
        "/api/auth/register",
        json=_registration_payload("requested@test.dev", token),
    )
    assert response.status_code == 401


def test_registration_rejects_non_password_firebase_provider(
    client, firebase_email_tokens
):
    token = firebase_email_tokens(
        "google-user@test.dev",
        uid="google-user",
        email_verified=True,
        provider="google.com",
    )
    response = client.post(
        "/api/auth/register",
        json=_registration_payload("google-user@test.dev", token),
    )
    assert response.status_code == 401


def test_verification_rejects_different_firebase_uid_for_existing_email(
    client, firebase_email_tokens
):
    email = "uid-bound-user@test.dev"
    registration_token = firebase_email_tokens(email, uid="original-uid")
    registration = client.post(
        "/api/auth/register",
        json=_registration_payload(email, registration_token),
    )
    assert registration.status_code == 201, registration.text

    impostor_token = firebase_email_tokens(
        email, uid="different-uid", email_verified=True
    )
    response = client.post(
        "/api/auth/firebase/email/verify", json={"id_token": impostor_token}
    )
    assert response.status_code == 404


def test_existing_verified_account_still_uses_mongo_login(client, firebase_email_tokens):
    token = firebase_email_tokens(
        "admin@test.dev", uid="new-admin-firebase-uid", email_verified=True
    )
    response = client.post(
        "/api/auth/register",
        json=_registration_payload("admin@test.dev", token),
    )
    assert response.status_code == 409

    login = client.post(
        "/api/auth/login", json={"email": "admin@test.dev", "password": "TestPass123!"}
    )
    assert login.status_code == 200, login.text
