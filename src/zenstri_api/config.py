from functools import cached_property

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    ENVIRONMENT: str = "local"
    PROJECT_ID: str
    FIREBASE_PROJECT_ID: str
    FIRESTORE_DATABASE: str = "(default)"
    FRONTEND_ORIGINS: str
    API_BASE_URL: str
    CLOUD_TASKS_LOCATION: str
    CLOUD_TASKS_QUEUE: str
    TASK_SHARED_SECRET: str = Field(min_length=1)
    GITHUB_APP_ID: str
    GITHUB_APP_SLUG: str
    GITHUB_APP_PRIVATE_KEY_BASE64: str
    GITHUB_APP_CLIENT_ID: str
    GITHUB_APP_CLIENT_SECRET: str
    GITHUB_APP_INSTALL_CALLBACK_URL: str
    DEMO_REPO_FULL_NAME: str | None = None

    @cached_property
    def frontend_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.FRONTEND_ORIGINS.split(",") if origin.strip()]

    @cached_property
    def cloud_tasks_queue_path_parts(self) -> tuple[str, str, str]:
        return (
            self.PROJECT_ID,
            self.CLOUD_TASKS_LOCATION,
            self.CLOUD_TASKS_QUEUE,
        )


def get_settings() -> Settings:
    return Settings()
