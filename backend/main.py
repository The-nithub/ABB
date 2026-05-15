"""
FastAPI entrypoint.

Run from this folder (backend):
  uvicorn main:app --reload

Optional: copy .env.example to .env and edit values.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.router import api_router
from config.settings import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        debug=settings.debug,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://127.0.0.1:5173",
            "http://localhost:5173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.get("/")
    def root() -> dict[str, str | list[str]]:
        """Home page is not used by the API; this avoids a bare 404 in the browser."""
        return {
            "message": "API is running. Open /docs for Swagger UI.",
            "try": [
                "/docs",
                "/api/health",
                "/api/pods",
                "/api/namespaces",
                "/api/dependencies",
            ],
        }

    application.include_router(api_router, prefix="/api")
    return application


app = create_app()
