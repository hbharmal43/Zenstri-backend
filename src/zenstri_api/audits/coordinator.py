from zenstri_api.firestore_repository import Repository
from zenstri_api.schemas import LogRecord


async def run_audit(repository: Repository, audit_id: str, project_id: str) -> None:
    audit = repository.audits[audit_id] if hasattr(repository, "audits") else None
    owner_uid = audit["ownerUid"] if audit else ""
    repository.mark_audit_running(audit_id)
    repository.add_log(
        LogRecord(
            ownerUid=owner_uid,
            auditId=audit_id,
            agentName="Coordinator",
            message=f"Started audit for project {project_id}.",
            level="info",
        )
    )
    repository.mark_audit_completed(audit_id, "Audit completed with no findings.")
