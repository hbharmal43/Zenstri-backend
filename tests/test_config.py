import pytest
from pydantic import ValidationError

from zenstri_api.config import Settings


def test_settings_parses_frontend_origins() -> None:
    settings = Settings(
        PROJECT_ID="zenstri-demo",
        FIREBASE_PROJECT_ID="zenstri-demo",
        FRONTEND_ORIGINS="http://localhost:5173,https://zenstri-demo.web.app",
        API_BASE_URL="http://localhost:8080",
        CLOUD_TASKS_LOCATION="us-central1",
        CLOUD_TASKS_QUEUE="audit-jobs",
        TASK_SHARED_SECRET="secret",
        GITHUB_APP_ID="123",
        GITHUB_APP_SLUG="zenstri-demo",
        GITHUB_APP_PRIVATE_KEY_BASE64="abc",
        GITHUB_APP_CLIENT_ID="client",
        GITHUB_APP_CLIENT_SECRET="client-secret",
        GITHUB_APP_INSTALL_CALLBACK_URL="http://localhost:8080/api/github/callback",
    )

    assert settings.frontend_origin_list == [
        "http://localhost:5173",
        "https://zenstri-demo.web.app",
    ]


def test_settings_requires_task_secret() -> None:
    with pytest.raises(ValidationError):
        Settings(
            PROJECT_ID="zenstri-demo",
            FIREBASE_PROJECT_ID="zenstri-demo",
            FRONTEND_ORIGINS="http://localhost:5173",
            API_BASE_URL="http://localhost:8080",
            CLOUD_TASKS_LOCATION="us-central1",
            CLOUD_TASKS_QUEUE="audit-jobs",
            TASK_SHARED_SECRET="",
            GITHUB_APP_ID="123",
            GITHUB_APP_SLUG="zenstri-demo",
            GITHUB_APP_PRIVATE_KEY_BASE64="abc",
            GITHUB_APP_CLIENT_ID="client",
            GITHUB_APP_CLIENT_SECRET="client-secret",
            GITHUB_APP_INSTALL_CALLBACK_URL="http://localhost:8080/api/github/callback",
        )
