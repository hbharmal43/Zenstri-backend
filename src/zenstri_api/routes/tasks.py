from fastapi import APIRouter, Depends

from zenstri_api.audits.coordinator import run_audit
from zenstri_api.dependencies import get_repository
from zenstri_api.firestore_repository import Repository
from zenstri_api.schemas import AuditTaskPayload
from zenstri_api.task_security import verify_task_secret

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


@router.post("/run-audit", dependencies=[Depends(verify_task_secret)])
async def run_audit_task(
    payload: AuditTaskPayload,
    repository: Repository = Depends(get_repository),
) -> dict[str, str]:
    await run_audit(repository=repository, audit_id=payload.auditId, project_id=payload.projectId)
    return {"status": "accepted"}
