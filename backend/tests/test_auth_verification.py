"""Tests for email OTP verification during registration."""

import pytest
from fastapi import HTTPException


def test_registration_requires_email_verification(client):
    email = "otp-user@test.dev"
    response = client.post(
        "/api/auth/register",
        json={
            "name": "OTP User",
            "email": email,
            "phone": "9000000011",
            "password": "TestPass123!",
            "confirm_password": "TestPass123!",
            "role": "distributor",
            "stall_number": "OTP-1",
        },
    )
    assert response.status_code == 201

    login_response = client.post(
        "/api/auth/login", json={"email": email, "password": "TestPass123!"}
    )
    assert login_response.status_code == 403

    request_response = client.post(
        "/api/auth/verify-email/request", json={"email": email}
    )
    assert request_response.status_code == 200
    code = request_response.json()["debug_code"]
    assert len(code) == 6

    verify_response = client.post(
        "/api/auth/verify-email/confirm", json={"email": email, "code": code}
    )
    assert verify_response.status_code == 200

    login_response = client.post(
        "/api/auth/login", json={"email": email, "password": "TestPass123!"}
    )
    assert login_response.status_code == 200
    assert login_response.json()["access_token"]


def test_smtp_failure_returns_development_code(client, monkeypatch):
    from app.api.routes import auth

    monkeypatch.setattr(auth.settings, "SMTP_HOST", "smtp.test.dev")
    monkeypatch.setattr(auth.settings, "SMTP_FROM_EMAIL", "noreply@test.dev")

    def fail_smtp(*args, **kwargs):
        raise OSError("Connection refused")

    monkeypatch.setattr(auth.smtplib, "SMTP", fail_smtp)
    email = "smtp-failure@test.dev"
    registration = client.post(
        "/api/auth/register",
        json={
            "name": "SMTP Failure",
            "email": email,
            "phone": "9000000012",
            "password": "TestPass123!",
            "confirm_password": "TestPass123!",
            "role": "distributor",
            "stall_number": "SMTP-1",
        },
    )
    assert registration.status_code == 201

    request = client.post("/api/auth/verify-email/request", json={"email": email})
    assert request.status_code == 200
    result = request.json()
    assert "use the development code" in result["detail"]
    assert len(result["debug_code"]) == 6

    confirmation = client.post(
        "/api/auth/verify-email/confirm",
        json={"email": email, "code": result["debug_code"]},
    )
    assert confirmation.status_code == 200


def test_smtp_failure_remains_service_unavailable_outside_development(monkeypatch):
    from app.api.routes import auth

    monkeypatch.setattr(auth.settings, "ENVIRONMENT", "production")
    monkeypatch.setattr(auth.settings, "SMTP_HOST", "smtp.test.dev")
    monkeypatch.setattr(auth.settings, "SMTP_FROM_EMAIL", "noreply@test.dev")

    def fail_smtp(*args, **kwargs):
        raise OSError("Connection refused")

    monkeypatch.setattr(auth.smtplib, "SMTP", fail_smtp)

    with pytest.raises(HTTPException) as exc:
        auth._send_verification_email("user@test.dev", "123456")

    assert exc.value.status_code == 503
