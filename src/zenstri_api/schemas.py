from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field, HttpUrl


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:16]}"


class UserProfile(BaseModel):
    displayName: str = ""
    email: str = ""
    photoURL: str = ""


class UserRecord(UserProfile):
    uid: str
    githubConnected: bool = False
    githubInstallationId: int | None = None
    createdAt: datetime = Field(default_factory=utc_now)
    updatedAt: datetime = Field(default_factory=utc_now)


class ProjectCreate(BaseModel):
    repoFullName: str = Field(pattern=r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
    liveUrl: HttpUrl


class ProjectRecord(BaseModel):
    id: str = Field(default_factory=lambda: new_id("project"))
    ownerUid: str
    repoFullName: str
    liveUrl: str
    githubInstallationId: int | None = None
    consentCurrent: bool = False
    lastAuditId: str | None = None
    createdAt: datetime = Field(default_factory=utc_now)
    updatedAt: datetime = Field(default_factory=utc_now)


class ConsentCreate(BaseModel):
    probeTypes: list[str]
    consentTextVersion: str


class ConsentRecord(BaseModel):
    id: str = Field(default_factory=lambda: new_id("consent"))
    ownerUid: str
    projectId: str
    probeTypes: list[str]
    consentTextVersion: str
    createdAt: datetime = Field(default_factory=utc_now)


class AuditCreate(BaseModel):
    projectId: str
    triggerType: Literal["on-demand", "push", "scheduled"] = "on-demand"


class AuditRecord(BaseModel):
    id: str = Field(default_factory=lambda: new_id("audit"))
    ownerUid: str
    projectId: str
    triggerType: str
    status: Literal["queued", "running", "completed", "failed"] = "queued"
    summary: str = ""
    startedAt: datetime | None = None
    completedAt: datetime | None = None
    createdAt: datetime = Field(default_factory=utc_now)
    updatedAt: datetime = Field(default_factory=utc_now)


class FindingRecord(BaseModel):
    id: str = Field(default_factory=lambda: new_id("finding"))
    ownerUid: str
    auditId: str
    plane: Literal["static", "dynamic", "infra"]
    checkType: str
    severity: Literal["critical", "high", "medium", "low", "info"]
    title: str
    proof: str
    status: Literal["open", "fixing", "fixed", "accepted-risk"] = "open"
    patchPrUrl: str | None = None
    fixGuidance: str | None = None
    createdAt: datetime = Field(default_factory=utc_now)


class LogRecord(BaseModel):
    id: str = Field(default_factory=lambda: new_id("log"))
    ownerUid: str
    auditId: str
    agentName: str
    message: str
    level: Literal["info", "warning", "error", "success"] = "info"
    createdAt: datetime = Field(default_factory=utc_now)


class AuditTaskPayload(BaseModel):
    auditId: str
    projectId: str
