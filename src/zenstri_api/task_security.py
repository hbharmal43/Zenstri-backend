from fastapi import Header, HTTPException, status

from zenstri_api.config import Settings
from zenstri_api.dependencies import get_settings_dependency


def verify_task_secret(
    x_zenstri_task_secret: str | None = Header(default=None, alias="X-Zenstri-Task-Secret"),
    settings: Settings = get_settings_dependency(),
) -> None:
    if x_zenstri_task_secret != settings.TASK_SHARED_SECRET:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid task secret",
        )
