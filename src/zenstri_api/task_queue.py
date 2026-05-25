import json
from typing import Protocol

from google.cloud import tasks_v2

from zenstri_api.config import Settings


class TaskQueue(Protocol):
    def enqueue_audit(self, audit_id: str, project_id: str) -> str: ...


def build_task_request(settings: Settings, url: str, payload: dict[str, str]) -> dict:
    parent = f"projects/{settings.PROJECT_ID}/locations/{settings.CLOUD_TASKS_LOCATION}/queues/{settings.CLOUD_TASKS_QUEUE}"
    return {
        "parent": parent,
        "task": {
            "http_request": {
                "http_method": tasks_v2.HttpMethod.POST,
                "url": url,
                "headers": {
                    "Content-Type": "application/json",
                    "X-Zenstri-Task-Secret": settings.TASK_SHARED_SECRET,
                },
                "body": json.dumps(payload).encode("utf-8"),
            }
        },
    }


class CloudTasksQueue:
    def __init__(self, settings: Settings, client: tasks_v2.CloudTasksClient | None = None) -> None:
        self.settings = settings
        self._client = client

    @property
    def client(self) -> tasks_v2.CloudTasksClient:
        if self._client is None:
            self._client = tasks_v2.CloudTasksClient()
        return self._client

    def enqueue_audit(self, audit_id: str, project_id: str) -> str:
        request = build_task_request(
            settings=self.settings,
            url=f"{self.settings.API_BASE_URL}/api/tasks/run-audit",
            payload={"auditId": audit_id, "projectId": project_id},
        )
        response = self.client.create_task(request=request)
        return response.name


class ImmediateTaskQueue:
    def __init__(self) -> None:
        self.enqueued: list[tuple[str, str]] = []

    def enqueue_audit(self, audit_id: str, project_id: str) -> str:
        self.enqueued.append((audit_id, project_id))
        return f"local/{audit_id}"
