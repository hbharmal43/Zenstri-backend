from urllib.parse import urlencode

from zenstri_api.config import Settings


def build_install_url(settings: Settings, state: str) -> str:
    query = urlencode({"state": state})
    return f"https://github.com/apps/{settings.GITHUB_APP_SLUG}/installations/new?{query}"
