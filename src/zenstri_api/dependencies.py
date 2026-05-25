from functools import lru_cache

from google.cloud import firestore

from zenstri_api.config import Settings
from zenstri_api.firestore_repository import FirestoreRepository, Repository
from zenstri_api.task_queue import CloudTasksQueue, TaskQueue


@lru_cache
def get_settings_dependency() -> Settings:
    return Settings()


@lru_cache
def get_firestore_client() -> firestore.Client:
    settings = get_settings_dependency()
    return firestore.Client(project=settings.PROJECT_ID, database=settings.FIRESTORE_DATABASE)


def get_repository() -> Repository:
    return FirestoreRepository(get_firestore_client())


def get_task_queue() -> TaskQueue:
    return CloudTasksQueue(get_settings_dependency())
