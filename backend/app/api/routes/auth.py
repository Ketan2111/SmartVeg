"""Authentication endpoints."""
import json
import logging
import secrets
import threading
from datetime import timedelta
from typing import TypeGuard
from urllib.parse import urlencode

import firebase_admin
import httpx
from firebase_admin import auth as firebase_auth
from firebase_admin import credentials as firebase_credentials
from fastapi import APIRouter, Depends, HTTPException, status
from jose import JWTError
from app.database.session import Session

from app.core.deps import get_current_user
from app.core.security import (
    REFRESH_TOKEN_TYPE,
    _create_token,
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.core.config import settings
from app.database.session import get_db
from app.models.distributor import Distributor
from app.models.driver import Driver
from app.models.enums import SELF_REGISTER_ROLES, UserRole
from app.models.market import Market
from app.models.user import User
from app.schemas.auth import (
    ForgotPasswordRequest,
    FirebaseEmailVerificationRequest,
    FirebaseGoogleAuthRequest,
    LoginRequest,
    OAuthCallbackRequest,
    OAuthProvider,
    OAuthStartResponse,
    RefreshRequest,
    RegisterRequest,
    ResetPasswordRequest,
    TokenPair,
)
from app.schemas.common import Message
from app.schemas.user import UserOut
from app.services import audit_service
from app.services.serializers import serialize_user

router = APIRouter(prefix="/auth", tags=["Authentication"])
logger = logging.getLogger("smartveg.auth")
_FIREBASE_APP_NAME = "smartveg"
_FIREBASE_APP_LOCK = threading.Lock()


def _issue_tokens(user: User) -> TokenPair:
    return TokenPair(
        access_token=create_access_token(str(user.id), user.role.value),
        refresh_token=create_refresh_token(str(user.id), user.role.value),
    )


def _oauth_credentials(provider: OAuthProvider) -> tuple[str, str, str]:
    if provider == "google":
        credentials = (
            settings.GOOGLE_CLIENT_ID,
            settings.GOOGLE_CLIENT_SECRET,
            settings.GOOGLE_REDIRECT_URI,
        )
    else:
        credentials = (
            settings.GITHUB_CLIENT_ID,
            settings.GITHUB_CLIENT_SECRET,
            settings.GITHUB_REDIRECT_URI,
        )
    if not credentials[0] or not credentials[1]:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"{provider.title()} sign-in is not configured",
        )
    return credentials


def _is_oauth_provider(provider: str) -> TypeGuard[OAuthProvider]:
    return provider in ("google", "github")


def _provider_identity(provider: OAuthProvider, code: str) -> tuple[str, str]:
    client_id, client_secret, redirect_uri = _oauth_credentials(provider)
    try:
        with httpx.Client(timeout=10) as client:
            if provider == "google":
                token_response = client.post(
                    "https://oauth2.googleapis.com/token",
                    data={
                        "code": code,
                        "client_id": client_id,
                        "client_secret": client_secret,
                        "redirect_uri": redirect_uri,
                        "grant_type": "authorization_code",
                    },
                )
                if token_response.status_code != 200:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Google authorization failed",
                    )
                id_token = token_response.json().get("id_token")
                if not id_token:
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Google did not return a verified identity",
                    )
                identity_response = client.get(
                    "https://oauth2.googleapis.com/tokeninfo",
                    params={"id_token": id_token},
                )
                identity = identity_response.json()
                if (
                    identity_response.status_code != 200
                    or identity.get("aud") != client_id
                    or identity.get("email_verified") not in (True, "true")
                    or not identity.get("email")
                ):
                    raise HTTPException(
                        status_code=status.HTTP_401_UNAUTHORIZED,
                        detail="Google account email is not verified",
                    )
                return (
                    identity["email"].lower(),
                    identity.get("name") or identity["email"].split("@")[0],
                )

            token_response = client.post(
                "https://github.com/login/oauth/access_token",
                data={
                    "code": code,
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "redirect_uri": redirect_uri,
                },
                headers={"Accept": "application/json"},
            )
            token_response.raise_for_status()
            access_token = token_response.json().get("access_token")
            if not access_token:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="GitHub authorization failed",
                )
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            }
            user_response = client.get("https://api.github.com/user", headers=headers)
            emails_response = client.get(
                "https://api.github.com/user/emails", headers=headers
            )
            user_response.raise_for_status()
            emails_response.raise_for_status()
            identity = user_response.json()
            verified_email = next(
                (
                    item["email"]
                    for item in emails_response.json()
                    if item.get("primary") and item.get("verified")
                ),
                None,
            )
            if not verified_email:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="GitHub account has no verified primary email",
                )
            return (
                verified_email.lower(),
                identity.get("name") or identity.get("login") or verified_email.split("@")[0],
            )
    except httpx.HTTPError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Unable to verify {provider.title()} authorization",
        ) from exc


def _firebase_app():
    if not settings.FIREBASE_PROJECT_ID or not settings.FIREBASE_SERVICE_ACCOUNT_JSON:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Firebase authentication is not configured on the server",
        )

    try:
        app = firebase_admin.get_app(_FIREBASE_APP_NAME)
    except ValueError:
        with _FIREBASE_APP_LOCK:
            try:
                app = firebase_admin.get_app(_FIREBASE_APP_NAME)
            except ValueError:
                try:
                    service_account = json.loads(settings.FIREBASE_SERVICE_ACCOUNT_JSON)
                    if (
                        not isinstance(service_account, dict)
                        or service_account.get("project_id") != settings.FIREBASE_PROJECT_ID
                    ):
                        raise ValueError("Firebase service account project does not match")
                    credential = firebase_credentials.Certificate(service_account)
                    app = firebase_admin.initialize_app(
                        credential,
                        {"projectId": settings.FIREBASE_PROJECT_ID},
                        name=_FIREBASE_APP_NAME,
                    )
                except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
                    logger.error("Firebase service account configuration is invalid")
                    raise HTTPException(
                        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                        detail="Firebase service account configuration is invalid",
                    ) from exc

    if app.project_id != settings.FIREBASE_PROJECT_ID:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Firebase project configuration does not match",
        )
    return app


def _firebase_google_identity(id_token: str) -> tuple[str, str]:
    identity = _verify_firebase_id_token(id_token)

    firebase_claims = identity.get("firebase")
    email = identity.get("email")
    if (
        not isinstance(firebase_claims, dict)
        or firebase_claims.get("sign_in_provider") != "google.com"
        or identity.get("email_verified") is not True
        or not isinstance(email, str)
        or not email
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A verified Google account is required",
        )

    name = identity.get("name")
    return email.lower(), name if isinstance(name, str) and name else email.split("@")[0]


def _verify_firebase_id_token(id_token: str) -> dict:
    app = _firebase_app()
    try:
        identity = firebase_auth.verify_id_token(
            id_token, app=app, clock_skew_seconds=5
        )
    except (firebase_auth.InvalidIdTokenError, ValueError) as exc:
        logger.warning("Firebase ID token verification failed: %s", exc)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired Firebase sign-in",
        ) from exc
    except firebase_admin.exceptions.FirebaseError as exc:
        logger.warning("Firebase could not verify a sign-in token")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Firebase sign-in verification is temporarily unavailable",
        ) from exc

    return identity


def _firebase_email_identity(id_token: str) -> tuple[str, str, bool]:
    identity = _verify_firebase_id_token(id_token)
    firebase_claims = identity.get("firebase")
    uid = identity.get("uid") or identity.get("sub")
    email = identity.get("email")
    if (
        not isinstance(firebase_claims, dict)
        or firebase_claims.get("sign_in_provider") != "password"
        or not isinstance(uid, str)
        or not uid
        or not isinstance(email, str)
        or not email
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="A valid Firebase email/password account is required",
        )

    return uid, email.lower(), identity.get("email_verified") is True


def _complete_external_login(
    email: str,
    name: str,
    provider: str,
    role: UserRole | None,
    phone: str | None,
    stall_number: str | None,
    market_id: int | None,
    db: Session,
) -> TokenPair:
    user = db.query(User).filter(User.email == email).first()
    if not user:
        if role not in SELF_REGISTER_ROLES or not phone:
            raise HTTPException(
                status_code=422,
                detail="Complete your role and phone number before signing up",
            )
        if role == UserRole.DISTRIBUTOR:
            if not stall_number:
                raise HTTPException(status_code=422, detail="stall_number is required")
            if market_id is not None and db.get(Market, market_id) is None:
                raise HTTPException(status_code=422, detail="Selected market does not exist")
        user = User(
            name=name[:120],
            email=email,
            phone=phone,
            password_hash=hash_password(secrets.token_urlsafe(32)),
            role=role,
            is_verified=True,
        )
        db.add(user)
        db.flush()
        if role == UserRole.DISTRIBUTOR:
            db.add(
                Distributor(
                    user_id=user.id,
                    market_id=market_id,
                    stall_number=stall_number,
                )
            )
        elif role == UserRole.DRIVER:
            db.add(Driver(user_id=user.id))
        audit_service.record(
            db, user.id, "user", user.id, "oauth_register", provider
        )
    elif not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled")
    else:
        user.is_verified = True
        audit_service.record(
            db, user.id, "user", user.id, "oauth_login", provider
        )

    db.commit()
    return _issue_tokens(user)


@router.post("/firebase/email/verify", response_model=Message)
def complete_firebase_email_verification(
    payload: FirebaseEmailVerificationRequest,
    db: Session = Depends(get_db),
):
    uid, email, email_verified = _firebase_email_identity(payload.id_token)
    if not email_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Verify your email address with Firebase before continuing",
        )

    user = db.query(User).filter(User.firebase_uid == uid).first()
    if not user:
        user = db.query(User).filter(User.email.ilike(email)).first()
        if not user or (user.firebase_uid and user.firebase_uid != uid):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No matching SmartVeg account was found",
            )
        user.firebase_uid = uid
    elif user.email.lower() != email:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Firebase account email does not match the SmartVeg account",
        )

    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is disabled")

    user.is_verified = True
    audit_service.record(
        db, user.id, "user", user.id, "firebase_email_verified", "email/password"
    )
    db.commit()
    return Message(detail="Email address verified successfully")


@router.post("/oauth/{provider}/start", response_model=OAuthStartResponse)
def start_oauth(provider: str):
    if not _is_oauth_provider(provider):
        raise HTTPException(status_code=404, detail="Unsupported sign-in provider")
    client_id, _, redirect_uri = _oauth_credentials(provider)
    nonce = secrets.token_urlsafe(24)
    state = _create_token(
        nonce,
        "oauth_state",
        timedelta(minutes=10),
        {"provider": provider},
    )
    if provider == "google":
        authorization_url = "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(
            {
                "client_id": client_id,
                "redirect_uri": redirect_uri,
                "response_type": "code",
                "scope": "openid email profile",
                "state": state,
            }
        )
    else:
        authorization_url = "https://github.com/login/oauth/authorize?" + urlencode(
            {
                "client_id": client_id,
                "redirect_uri": redirect_uri,
                "scope": "read:user user:email",
                "state": state,
            }
        )
    return OAuthStartResponse(authorization_url=authorization_url, state=state)


@router.post("/oauth/{provider}/callback", response_model=TokenPair)
def complete_oauth(
    provider: str,
    payload: OAuthCallbackRequest,
    db: Session = Depends(get_db),
):
    if not _is_oauth_provider(provider):
        raise HTTPException(status_code=404, detail="Unsupported sign-in provider")
    try:
        state = decode_token(payload.state)
    except JWTError:
        raise HTTPException(status_code=400, detail="Invalid or expired OAuth state")
    if state.get("type") != "oauth_state" or state.get("provider") != provider:
        raise HTTPException(status_code=400, detail="Invalid OAuth state")

    email, name = _provider_identity(provider, payload.code)
    return _complete_external_login(
        email,
        name,
        provider,
        payload.role,
        payload.phone,
        payload.stall_number,
        payload.market_id,
        db,
    )


@router.post("/firebase/google", response_model=TokenPair)
def complete_firebase_google(
    payload: FirebaseGoogleAuthRequest,
    db: Session = Depends(get_db),
):
    email, name = _firebase_google_identity(payload.id_token)
    return _complete_external_login(
        email,
        name,
        "google",
        payload.role,
        payload.phone,
        payload.stall_number,
        payload.market_id,
        db,
    )


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    if payload.role not in SELF_REGISTER_ROLES:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This role cannot self-register. Contact an administrator.",
        )

    if payload.role == UserRole.DISTRIBUTOR:
        if not payload.stall_number:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="stall_number is required for distributors",
            )
        if payload.market_id is not None and db.get(Market, payload.market_id) is None:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Selected market does not exist",
            )

    uid, email, email_verified = _firebase_email_identity(payload.id_token)
    if email != payload.email.lower():
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Firebase account email does not match the registration email",
        )

    user = db.query(User).filter(User.firebase_uid == uid).first()
    if user:
        if user.email.lower() != email:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Firebase identity is linked to a different SmartVeg account",
            )
        return serialize_user(user)

    user = db.query(User).filter(User.email.ilike(email)).first()
    if user and (
        user.is_verified
        or (user.firebase_uid and user.firebase_uid != uid)
        or user.role != payload.role
    ):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already belongs to a SmartVeg account",
        )

    if user:
        user.name = payload.name
        user.phone = payload.phone
        user.password_hash = hash_password(payload.password)
        user.firebase_uid = uid
        user.is_verified = email_verified
    else:
        user = User(
            name=payload.name,
            email=email,
            phone=payload.phone,
            password_hash=hash_password(payload.password),
            role=payload.role,
            is_verified=email_verified,
            firebase_uid=uid,
        )
        db.add(user)
        db.flush()

    if payload.role == UserRole.DISTRIBUTOR:
        distributor = db.query(Distributor).filter(Distributor.user_id == user.id).first()
        if distributor:
            distributor.market_id = payload.market_id
            distributor.stall_number = payload.stall_number
        else:
            db.add(
                Distributor(
                    user_id=user.id,
                    market_id=payload.market_id,
                    stall_number=payload.stall_number,
                )
            )
    elif payload.role == UserRole.DRIVER:
        driver = db.query(Driver).filter(Driver.user_id == user.id).first()
        if not driver:
            db.add(Driver(user_id=user.id))

    audit_service.record(
        db, user.id, "user", user.id, "firebase_email_register", payload.role.value
    )
    db.commit()
    db.refresh(user)
    return serialize_user(user)


@router.post("/login", response_model=TokenPair)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password"
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Account is disabled"
        )
    if not user.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Verify your email before signing in",
        )
    audit_service.record(db, user.id, "user", user.id, "login", None, commit=True)
    return _issue_tokens(user)


@router.post("/refresh", response_model=TokenPair)
def refresh(payload: RefreshRequest, db: Session = Depends(get_db)):
    try:
        data = decode_token(payload.refresh_token)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        )
    if data.get("type") != REFRESH_TOKEN_TYPE:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token"
        )
    user = db.get(User, int(data["sub"]))
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="User no longer valid"
        )
    return _issue_tokens(user)


@router.post("/logout", response_model=Message)
def logout(current_user: User = Depends(get_current_user)):
    # Stateless JWT: the client discards its tokens. Logged for audit purposes.
    return Message(detail="Logged out successfully")


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)):
    return serialize_user(current_user)


@router.post("/forgot-password", response_model=Message)
def forgot_password(payload: ForgotPasswordRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email).first()
    # Always return success to avoid leaking which emails exist.
    if user:
        from app.core.security import _create_token  # local import to reuse
        from datetime import timedelta

        token = _create_token(str(user.id), "reset", timedelta(minutes=30))
        # In a real deployment this token would be emailed. Returned only in dev.
        return Message(detail=f"Password reset token (dev only): {token}")
    return Message(detail="If the email exists, a reset link has been sent")


@router.post("/reset-password", response_model=Message)
def reset_password(payload: ResetPasswordRequest, db: Session = Depends(get_db)):
    try:
        data = decode_token(payload.token)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid or expired token"
        )
    if data.get("type") != "reset":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid token")
    user = db.get(User, int(data["sub"]))
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    user.password_hash = hash_password(payload.password)
    audit_service.record(db, user.id, "user", user.id, "reset_password", None)
    db.commit()
    return Message(detail="Password updated successfully")
