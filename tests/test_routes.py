from fastapi.testclient import TestClient

from zenstri_api.config import Settings
from zenstri_api.dependencies import get_settings_dependency
from zenstri_api.main import create_app


def test_health_route(settings: Settings) -> None:
    app = create_app()
    app.dependency_overrides[get_settings_dependency] = lambda: settings
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "zenstri-api"}
