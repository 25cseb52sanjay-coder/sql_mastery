from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.routers import auth, content, health, practice, progress, projects


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        openapi_url=f"{settings.api_prefix}/openapi.json",
        docs_url=f"{settings.api_prefix}/docs",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, prefix=settings.api_prefix, tags=["health"])
    app.include_router(auth.router, prefix=f"{settings.api_prefix}/auth", tags=["auth"])
    app.include_router(content.router, prefix=settings.api_prefix, tags=["content"])
    app.include_router(practice.router, prefix=settings.api_prefix, tags=["practice"])
    app.include_router(projects.router, prefix=settings.api_prefix, tags=["projects"])
    app.include_router(progress.router, prefix=settings.api_prefix, tags=["progress"])
    return app


app = create_app()
