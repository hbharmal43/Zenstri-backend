from google.cloud import firestore
from typing import Protocol

from zenstri_api.schemas import (
    AuditRecord,
    ConsentCreate,
    ConsentRecord,
    FindingRecord,
    LogRecord,
    ProjectCreate,
    ProjectRecord,
    UserProfile,
    UserRecord,
    utc_now,
)


class Repository(Protocol):
    def upsert_user(self, uid: str, profile: UserProfile) -> UserRecord: ...
    def connect_github_installation(self, uid: str, installation_id: int) -> UserRecord: ...
    def list_projects(self, owner_uid: str) -> list[ProjectRecord]: ...
    def create_project(self, owner_uid: str, request: ProjectCreate) -> ProjectRecord: ...
    def get_project_for_owner(self, owner_uid: str, project_id: str) -> ProjectRecord: ...
    def create_consent(
        self, owner_uid: str, project_id: str, request: ConsentCreate
    ) -> ConsentRecord: ...
    def create_audit(self, owner_uid: str, project_id: str, trigger_type: str) -> AuditRecord: ...
    def mark_audit_running(self, audit_id: str) -> None: ...
    def mark_audit_completed(self, audit_id: str, summary: str) -> None: ...
    def mark_audit_failed(self, audit_id: str, summary: str) -> None: ...
    def add_log(self, log: LogRecord) -> LogRecord: ...
    def add_finding(self, finding: FindingRecord) -> FindingRecord: ...
    def update_finding_pr(self, audit_id: str, finding_id: str, patch_pr_url: str) -> None: ...


class InMemoryRepository:
    def __init__(self) -> None:
        self.users: dict[str, dict] = {}
        self.projects: dict[str, dict] = {}
        self.audits: dict[str, dict] = {}
        self.consents: dict[str, dict] = {}
        self.findings: dict[str, dict[str, dict]] = {}
        self.logs: dict[str, dict[str, dict]] = {}

    def upsert_user(self, uid: str, profile: UserProfile) -> UserRecord:
        existing = self.users.get(uid, {})
        record = UserRecord(
            uid=uid,
            displayName=profile.displayName,
            email=profile.email,
            photoURL=profile.photoURL,
            githubConnected=bool(existing.get("githubConnected", False)),
            githubInstallationId=existing.get("githubInstallationId"),
            createdAt=existing.get("createdAt", utc_now()),
            updatedAt=utc_now(),
        )
        self.users[uid] = record.model_dump()
        return record

    def connect_github_installation(self, uid: str, installation_id: int) -> UserRecord:
        existing = self.users.get(uid, {})
        record = UserRecord(
            uid=uid,
            displayName=existing.get("displayName", ""),
            email=existing.get("email", ""),
            photoURL=existing.get("photoURL", ""),
            githubConnected=True,
            githubInstallationId=installation_id,
            createdAt=existing.get("createdAt", utc_now()),
            updatedAt=utc_now(),
        )
        self.users[uid] = record.model_dump()
        return record

    def list_projects(self, owner_uid: str) -> list[ProjectRecord]:
        return [
            ProjectRecord(**project)
            for project in self.projects.values()
            if project["ownerUid"] == owner_uid
        ]

    def create_project(self, owner_uid: str, request: ProjectCreate) -> ProjectRecord:
        record = ProjectRecord(
            ownerUid=owner_uid,
            repoFullName=request.repoFullName,
            liveUrl=str(request.liveUrl),
        )
        self.projects[record.id] = record.model_dump()
        return record

    def get_project_for_owner(self, owner_uid: str, project_id: str) -> ProjectRecord:
        project = self.projects[project_id]
        if project["ownerUid"] != owner_uid:
            raise KeyError(project_id)
        return ProjectRecord(**project)

    def create_consent(
        self, owner_uid: str, project_id: str, request: ConsentCreate
    ) -> ConsentRecord:
        record = ConsentRecord(
            ownerUid=owner_uid,
            projectId=project_id,
            probeTypes=request.probeTypes,
            consentTextVersion=request.consentTextVersion,
        )
        self.consents[record.id] = record.model_dump()
        self.projects[project_id]["consentCurrent"] = True
        self.projects[project_id]["updatedAt"] = utc_now()
        return record

    def create_audit(self, owner_uid: str, project_id: str, trigger_type: str) -> AuditRecord:
        record = AuditRecord(ownerUid=owner_uid, projectId=project_id, triggerType=trigger_type)
        self.audits[record.id] = record.model_dump()
        self.projects[project_id]["lastAuditId"] = record.id
        self.projects[project_id]["updatedAt"] = utc_now()
        return record

    def mark_audit_running(self, audit_id: str) -> None:
        self.audits[audit_id]["status"] = "running"
        self.audits[audit_id]["startedAt"] = utc_now()
        self.audits[audit_id]["updatedAt"] = utc_now()

    def mark_audit_completed(self, audit_id: str, summary: str) -> None:
        self.audits[audit_id]["status"] = "completed"
        self.audits[audit_id]["summary"] = summary
        self.audits[audit_id]["completedAt"] = utc_now()
        self.audits[audit_id]["updatedAt"] = utc_now()

    def mark_audit_failed(self, audit_id: str, summary: str) -> None:
        self.audits[audit_id]["status"] = "failed"
        self.audits[audit_id]["summary"] = summary
        self.audits[audit_id]["completedAt"] = utc_now()
        self.audits[audit_id]["updatedAt"] = utc_now()

    def add_log(self, log: LogRecord) -> LogRecord:
        self.logs.setdefault(log.auditId, {})[log.id] = log.model_dump()
        return log

    def add_finding(self, finding: FindingRecord) -> FindingRecord:
        self.findings.setdefault(finding.auditId, {})[finding.id] = finding.model_dump()
        return finding

    def update_finding_pr(self, audit_id: str, finding_id: str, patch_pr_url: str) -> None:
        self.findings[audit_id][finding_id]["patchPrUrl"] = patch_pr_url


def clean_for_firestore(value: dict) -> dict:
    return {key: item for key, item in value.items() if item is not None}


class FirestoreRepository:
    def __init__(self, client: firestore.Client) -> None:
        self.client = client

    def upsert_user(self, uid: str, profile: UserProfile) -> UserRecord:
        ref = self.client.collection("users").document(uid)
        snapshot = ref.get()
        existing = snapshot.to_dict() if snapshot.exists else {}
        record = UserRecord(
            uid=uid,
            displayName=profile.displayName,
            email=profile.email,
            photoURL=profile.photoURL,
            githubConnected=bool(existing.get("githubConnected", False)),
            githubInstallationId=existing.get("githubInstallationId"),
            createdAt=existing.get("createdAt", utc_now()),
            updatedAt=utc_now(),
        )
        ref.set(clean_for_firestore(record.model_dump()), merge=True)
        return record

    def connect_github_installation(self, uid: str, installation_id: int) -> UserRecord:
        ref = self.client.collection("users").document(uid)
        snapshot = ref.get()
        existing = snapshot.to_dict() if snapshot.exists else {}
        record = UserRecord(
            uid=uid,
            displayName=existing.get("displayName", ""),
            email=existing.get("email", ""),
            photoURL=existing.get("photoURL", ""),
            githubConnected=True,
            githubInstallationId=installation_id,
            createdAt=existing.get("createdAt", utc_now()),
            updatedAt=utc_now(),
        )
        ref.set(clean_for_firestore(record.model_dump()), merge=True)
        return record

    def list_projects(self, owner_uid: str) -> list[ProjectRecord]:
        docs = (
            self.client.collection("projects")
            .where("ownerUid", "==", owner_uid)
            .stream()
        )
        return [ProjectRecord(id=doc.id, **doc.to_dict()) for doc in docs]

    def create_project(self, owner_uid: str, request: ProjectCreate) -> ProjectRecord:
        record = ProjectRecord(
            ownerUid=owner_uid,
            repoFullName=request.repoFullName,
            liveUrl=str(request.liveUrl),
        )
        self.client.collection("projects").document(record.id).set(
            clean_for_firestore(record.model_dump(exclude={"id"}))
        )
        return record

    def get_project_for_owner(self, owner_uid: str, project_id: str) -> ProjectRecord:
        snapshot = self.client.collection("projects").document(project_id).get()
        if not snapshot.exists:
            raise KeyError(project_id)
        data = snapshot.to_dict()
        if data["ownerUid"] != owner_uid:
            raise KeyError(project_id)
        return ProjectRecord(id=snapshot.id, **data)

    def create_consent(
        self, owner_uid: str, project_id: str, request: ConsentCreate
    ) -> ConsentRecord:
        record = ConsentRecord(
            ownerUid=owner_uid,
            projectId=project_id,
            probeTypes=request.probeTypes,
            consentTextVersion=request.consentTextVersion,
        )
        self.client.collection("projects").document(project_id).collection("consents").document(
            record.id
        ).set(clean_for_firestore(record.model_dump(exclude={"id"})))
        self.client.collection("projects").document(project_id).set(
            {"consentCurrent": True, "updatedAt": utc_now()},
            merge=True,
        )
        return record

    def create_audit(self, owner_uid: str, project_id: str, trigger_type: str) -> AuditRecord:
        record = AuditRecord(ownerUid=owner_uid, projectId=project_id, triggerType=trigger_type)
        self.client.collection("audits").document(record.id).set(
            clean_for_firestore(record.model_dump(exclude={"id"}))
        )
        self.client.collection("projects").document(project_id).set(
            {"lastAuditId": record.id, "updatedAt": utc_now()},
            merge=True,
        )
        return record

    def mark_audit_running(self, audit_id: str) -> None:
        self.client.collection("audits").document(audit_id).set(
            {"status": "running", "startedAt": utc_now(), "updatedAt": utc_now()},
            merge=True,
        )

    def mark_audit_completed(self, audit_id: str, summary: str) -> None:
        self.client.collection("audits").document(audit_id).set(
            {
                "status": "completed",
                "summary": summary,
                "completedAt": utc_now(),
                "updatedAt": utc_now(),
            },
            merge=True,
        )

    def mark_audit_failed(self, audit_id: str, summary: str) -> None:
        self.client.collection("audits").document(audit_id).set(
            {
                "status": "failed",
                "summary": summary,
                "completedAt": utc_now(),
                "updatedAt": utc_now(),
            },
            merge=True,
        )

    def add_log(self, log: LogRecord) -> LogRecord:
        self.client.collection("audits").document(log.auditId).collection("logs").document(
            log.id
        ).set(clean_for_firestore(log.model_dump(exclude={"id"})))
        return log

    def add_finding(self, finding: FindingRecord) -> FindingRecord:
        self.client.collection("audits").document(finding.auditId).collection(
            "findings"
        ).document(finding.id).set(clean_for_firestore(finding.model_dump(exclude={"id"})))
        return finding

    def update_finding_pr(self, audit_id: str, finding_id: str, patch_pr_url: str) -> None:
        self.client.collection("audits").document(audit_id).collection("findings").document(
            finding_id
        ).set({"patchPrUrl": patch_pr_url, "status": "fixing"}, merge=True)
