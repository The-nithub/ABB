"""Root API router — add feature routers here as you build them."""

from fastapi import APIRouter

from api.routes import dependencies, health, k8s

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(k8s.router, tags=["kubernetes"])
api_router.include_router(dependencies.router, tags=["graph"])
