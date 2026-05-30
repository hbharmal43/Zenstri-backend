from zenstri_api.firestore_repository import InMemoryRepository
from zenstri_api.schemas import ProjectCreate, UserProfile


def test_upsert_user_creates_user_document() -> None:
    repo = InMemoryRepository()

    user = repo.upsert_user(
        uid="uid-1",
        profile=UserProfile(
            displayName="Ada",
            email="ada@example.com",
            photoURL="https://example.com/ada.png",
        ),
    )

    assert user.uid == "uid-1"
    assert user.email == "ada@example.com"
    assert repo.users["uid-1"]["displayName"] == "Ada"


def test_connect_github_installation_marks_user_connected() -> None:
    repo = InMemoryRepository()
    repo.upsert_user(
        uid="uid-1",
        profile=UserProfile(
            displayName="Ada",
            email="ada@example.com",
            photoURL="https://example.com/ada.png",
        ),
    )

    user = repo.connect_github_installation(uid="uid-1", installation_id=12345)

    assert user.githubConnected is True
    assert user.githubInstallationId == 12345
    assert repo.users["uid-1"]["githubInstallationId"] == 12345


def test_create_project_sets_owner_and_consent_false() -> None:
    repo = InMemoryRepository()

    project = repo.create_project(
        owner_uid="uid-1",
        request=ProjectCreate(
            repoFullName="demo/app",
            liveUrl="https://demo.example",
        ),
    )

    assert project.ownerUid == "uid-1"
    assert project.repoFullName == "demo/app"
    assert project.consentCurrent is False


def test_create_audit_sets_queued_status_and_last_audit() -> None:
    repo = InMemoryRepository()
    project = repo.create_project(
        owner_uid="uid-1",
        request=ProjectCreate(
            repoFullName="demo/app",
            liveUrl="https://demo.example",
        ),
    )

    audit = repo.create_audit(owner_uid="uid-1", project_id=project.id, trigger_type="on-demand")

    assert audit.status == "queued"
    assert repo.projects[project.id]["lastAuditId"] == audit.id
