from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from zenstri_api.dependencies import get_settings_dependency
from zenstri_api.routes import audits, github, health, projects, tasks, users


def create_app() -> FastAPI:
    settings = get_settings_dependency()
    app = FastAPI(title="Zenstri API", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.frontend_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )

    app.include_router(health.router)
    app.include_router(users.router)
    app.include_router(projects.router)
    app.include_router(audits.router)
    app.include_router(tasks.router)
    app.include_router(github.router)
    return app


app = create_app()
