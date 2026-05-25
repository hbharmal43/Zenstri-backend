from zenstri_api.task_queue import build_task_request


def test_build_task_request_sets_json_body_and_secret(settings) -> None:
    request = build_task_request(
        settings=settings,
        url="http://localhost:8080/api/tasks/run-audit",
        payload={"auditId": "audit-1", "projectId": "project-1"},
    )

    task = request["task"]
    assert request["parent"].endswith("/locations/us-central1/queues/audit-jobs")
    assert task["http_request"]["url"] == "http://localhost:8080/api/tasks/run-audit"
    assert task["http_request"]["headers"]["X-Zenstri-Task-Secret"] == "dev-task-secret"
