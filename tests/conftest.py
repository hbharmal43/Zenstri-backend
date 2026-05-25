import pytest

from zenstri_api.config import Settings


@pytest.fixture
def settings() -> Settings:
    return Settings(
        PROJECT_ID="zenstri-demo",
        FIREBASE_PROJECT_ID="zenstri-demo",
        FRONTEND_ORIGINS="http://localhost:5173",
        API_BASE_URL="http://localhost:8080",
        CLOUD_TASKS_LOCATION="us-central1",
        CLOUD_TASKS_QUEUE="audit-jobs",
        TASK_SHARED_SECRET="dev-task-secret",
        GITHUB_APP_ID="123456",
        GITHUB_APP_SLUG="zenstri-demo",
        GITHUB_APP_PRIVATE_KEY_BASE64="ZmFrZS1wZW0=",
        GITHUB_APP_CLIENT_ID="Iv1.example",
        GITHUB_APP_CLIENT_SECRET="client-secret",
        GITHUB_APP_INSTALL_CALLBACK_URL="http://localhost:8080/api/github/callback",
        DEMO_REPO_FULL_NAME="demo-owner/planted-vuln-app",
    )
