from fastapi import APIRouter, Depends, HTTPException

from zenstri_api.auth import AuthenticatedUser, get_current_user
from zenstri_api.dependencies import get_repository
from zenstri_api.firestore_repository import Repository
from zenstri_api.schemas import ConsentCreate, ConsentRecord, ProjectCreate, ProjectRecord

router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("", response_model=list[ProjectRecord])
def list_projects(
    current_user: AuthenticatedUser = Depends(get_current_user),
    repository: Repository = Depends(get_repository),
) -> list[ProjectRecord]:
    return repository.list_projects(current_user.uid)


@router.post("", response_model=ProjectRecord)
def create_project(
    request: ProjectCreate,
    current_user: AuthenticatedUser = Depends(get_current_user),
    repository: Repository = Depends(get_repository),
) -> ProjectRecord:
    return repository.create_project(current_user.uid, request)


@router.post("/{project_id}/consents", response_model=ConsentRecord)
def create_project_consent(
    project_id: str,
    request: ConsentCreate,
    current_user: AuthenticatedUser = Depends(get_current_user),
    repository: Repository = Depends(get_repository),
) -> ConsentRecord:
    try:
        repository.get_project_for_owner(current_user.uid, project_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Project not found") from exc
    return repository.create_consent(current_user.uid, project_id, request)
