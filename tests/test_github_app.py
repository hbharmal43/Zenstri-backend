from zenstri_api.github_app import build_install_url


def test_build_install_url_includes_app_slug_and_state(settings) -> None:
    url = build_install_url(settings=settings, state="uid-1")

    assert url == "https://github.com/apps/zenstri-demo/installations/new?state=uid-1"
