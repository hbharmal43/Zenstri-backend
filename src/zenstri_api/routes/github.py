from fastapi import APIRouter, Depends, HTTPException

from zenstri_api.auth import AuthenticatedUser, get_current_user
from zenstri_api.config import Settings
from zenstri_api.dependencies import get_repository, get_settings_dependency
from zenstri_api.firestore_repository import Repository
from zenstri_api.github_app import build_install_url

router = APIRouter(prefix="/api/github", tags=["github"])


@router.get("/install-url")
def get_github_install_url(
    current_user: AuthenticatedUser = Depends(get_current_user),
    settings: Settings = Depends(get_settings_dependency),
) -> dict[str, str]:
    return {"installUrl": build_install_url(settings=settings, state=current_user.uid)}


@router.get("/callback")
def github_install_callback(
    state: str,
    installation_id: int,
    repository: Repository = Depends(get_repository),
) -> dict[str, int | str]:
    if not state:
        raise HTTPException(status_code=400, detail="Missing GitHub state")

    repository.connect_github_installation(uid=state, installation_id=installation_id)
    return {"status": "connected", "installationId": installation_id}
