from fastapi import APIRouter, Depends

from zenstri_api.auth import AuthenticatedUser, get_current_user
from zenstri_api.dependencies import get_repository
from zenstri_api.firestore_repository import Repository
from zenstri_api.schemas import UserProfile, UserRecord

router = APIRouter(prefix="/api/users", tags=["users"])


@router.post("/me", response_model=UserRecord)
def sync_current_user(
    profile: UserProfile,
    current_user: AuthenticatedUser = Depends(get_current_user),
    repository: Repository = Depends(get_repository),
) -> UserRecord:
    if not profile.email and current_user.email:
        profile.email = current_user.email
    if not profile.displayName and current_user.display_name:
        profile.displayName = current_user.display_name
    if not profile.photoURL and current_user.photo_url:
        profile.photoURL = current_user.photo_url
    return repository.upsert_user(current_user.uid, profile)
