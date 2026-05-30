from fastapi.testclient import TestClient

from zenstri_api.auth import AuthenticatedUser, get_current_user
from zenstri_api.config import Settings
from zenstri_api.dependencies import get_repository, get_settings_dependency, get_task_queue
from zenstri_api.firestore_repository import InMemoryRepository
from zenstri_api.main import create_app
from zenstri_api.task_queue import ImmediateTaskQueue


def test_health_route(settings: Settings) -> None:
    app = create_app()
    app.dependency_overrides[get_settings_dependency] = lambda: settings
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "zenstri-api"}


def test_user_project_and_audit_flow(settings: Settings) -> None:
    repo = InMemoryRepository()
    task_queue = ImmediateTaskQueue()
    app = create_app()
    app.dependency_overrides[get_settings_dependency] = lambda: settings
    app.dependency_overrides[get_repository] = lambda: repo
    app.dependency_overrides[get_task_queue] = lambda: task_queue
    app.dependency_overrides[get_current_user] = lambda: AuthenticatedUser(
        uid="uid-1",
        email="ada@example.com",
        display_name="Ada",
        photo_url="https://example.com/ada.png",
    )
    client = TestClient(app)

    user_response = client.post(
        "/api/users/me",
        json={
            "displayName": "Ada",
            "email": "ada@example.com",
            "photoURL": "https://example.com/ada.png",
        },
    )
    assert user_response.status_code == 200
    assert user_response.json()["uid"] == "uid-1"

    project_response = client.post(
        "/api/projects",
        json={"repoFullName": "demo/app", "liveUrl": "https://demo.example"},
    )
    assert project_response.status_code == 200
    project_id = project_response.json()["id"]

    consent_response = client.post(
        f"/api/projects/{project_id}/consents",
        json={
            "probeTypes": ["headers", "cors", "rate-limit", "source-map", "console"],
            "consentTextVersion": "2026-05-24",
        },
    )
    assert consent_response.status_code == 200

    audit_response = client.post(
        "/api/audits",
        json={"projectId": project_id, "triggerType": "on-demand"},
    )
    assert audit_response.status_code == 200
    assert audit_response.json()["status"] == "queued"
    assert task_queue.enqueued[0][1] == project_id


def test_github_install_url_route(settings: Settings) -> None:
    repo = InMemoryRepository()
    app = create_app()
    app.dependency_overrides[get_settings_dependency] = lambda: settings
    app.dependency_overrides[get_repository] = lambda: repo
    app.dependency_overrides[get_current_user] = lambda: AuthenticatedUser(
        uid="uid-1",
        email="ada@example.com",
        display_name="Ada",
        photo_url="https://example.com/ada.png",
    )
    client = TestClient(app)

    response = client.get("/api/github/install-url")

    assert response.status_code == 200
    assert response.json() == {
        "installUrl": "https://github.com/apps/zenstri-demo/installations/new?state=uid-1"
    }


def test_github_callback_stores_installation(settings: Settings) -> None:
    repo = InMemoryRepository()
    app = create_app()
    app.dependency_overrides[get_settings_dependency] = lambda: settings
    app.dependency_overrides[get_repository] = lambda: repo
    client = TestClient(app)

    response = client.get("/api/github/callback?state=uid-1&installation_id=12345")

    assert response.status_code == 200
    assert response.json() == {"status": "connected", "installationId": 12345}
    assert repo.users["uid-1"]["githubConnected"] is True
    assert repo.users["uid-1"]["githubInstallationId"] == 12345
