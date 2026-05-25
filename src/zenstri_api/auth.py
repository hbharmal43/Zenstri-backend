from dataclasses import dataclass
from typing import Callable

import firebase_admin
from fastapi import Header, HTTPException, status
from firebase_admin import auth as firebase_auth


@dataclass(frozen=True)
class AuthenticatedUser:
    uid: str
    email: str
    display_name: str
    photo_url: str


def ensure_firebase_app() -> None:
    if not firebase_admin._apps:
        firebase_admin.initialize_app()


def verify_firebase_token(token: str) -> dict[str, object]:
    ensure_firebase_app()
    return firebase_auth.verify_id_token(token)


def verify_authorization_header(
    authorization: str | None,
    verify_token: Callable[[str], dict[str, object]] = verify_firebase_token,
) -> AuthenticatedUser:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Firebase bearer token",
        )

    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing Firebase bearer token",
        )

    try:
        decoded = verify_token(token)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Firebase bearer token",
        ) from exc

    uid = str(decoded.get("uid") or decoded.get("sub") or "")
    if not uid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Firebase token did not include a uid",
        )

    return AuthenticatedUser(
        uid=uid,
        email=str(decoded.get("email") or ""),
        display_name=str(decoded.get("name") or ""),
        photo_url=str(decoded.get("picture") or ""),
    )


def get_current_user(authorization: str | None = Header(default=None)) -> AuthenticatedUser:
    return verify_authorization_header(authorization)
