from functools import lru_cache

from zenstri_api.config import Settings


@lru_cache
def get_settings_dependency() -> Settings:
    return Settings()
