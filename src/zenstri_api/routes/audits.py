from fastapi import APIRouter, Depends, HTTPException

from zenstri_api.auth import AuthenticatedUser, get_current_user
from zenstri_api.dependencies import get_repository, get_task_queue
from zenstri_api.firestore_repository import Repository
from zenstri_api.schemas import AuditCreate, AuditRecord
from zenstri_api.task_queue import TaskQueue

router = APIRouter(prefix="/api/audits", tags=["audits"])


@router.post("", response_model=AuditRecord)
def create_audit(
    request: AuditCreate,
    current_user: AuthenticatedUser = Depends(get_current_user),
    repository: Repository = Depends(get_repository),
    task_queue: TaskQueue = Depends(get_task_queue),
) -> AuditRecord:
    try:
        project = repository.get_project_for_owner(current_user.uid, request.projectId)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Project not found") from exc

    if not project.consentCurrent:
        raise HTTPException(status_code=403, detail="Consent is required before live-site probes")

    audit = repository.create_audit(current_user.uid, request.projectId, request.triggerType)
    task_queue.enqueue_audit(audit.id, request.projectId)
    return audit
