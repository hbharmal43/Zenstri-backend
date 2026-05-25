import pytest
from fastapi import HTTPException

from zenstri_api.auth import AuthenticatedUser, verify_authorization_header


def test_verify_authorization_header_accepts_valid_bearer_token() -> None:
    def fake_verify(token: str) -> dict[str, object]:
        assert token == "valid-token"
        return {
            "uid": "uid-123",
            "email": "ada@example.com",
            "name": "Ada",
            "picture": "https://example.com/ada.png",
        }

    user = verify_authorization_header("Bearer valid-token", verify_token=fake_verify)

    assert user == AuthenticatedUser(
        uid="uid-123",
        email="ada@example.com",
        display_name="Ada",
        photo_url="https://example.com/ada.png",
    )


def test_verify_authorization_header_rejects_missing_header() -> None:
    with pytest.raises(HTTPException) as exc:
        verify_authorization_header(None, verify_token=lambda token: {})

    assert exc.value.status_code == 401


def test_verify_authorization_header_rejects_invalid_token() -> None:
    def fake_verify(token: str) -> dict[str, object]:
        raise ValueError("bad token")

    with pytest.raises(HTTPException) as exc:
        verify_authorization_header("Bearer invalid", verify_token=fake_verify)

    assert exc.value.status_code == 401
