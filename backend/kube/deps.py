"""FastAPI dependency: one shared Kubernetes client per process."""

from functools import lru_cache

from fastapi import HTTPException

from config.settings import get_settings
from kube.cluster_service import KubernetesClusterService


@lru_cache(maxsize=1)
def _cluster_service_for_settings(cache_key: str) -> KubernetesClusterService:
    """
    cache_key ties the client to kubeconfig path from settings.

    ``get_settings()`` is cached, so this stays stable for the process lifetime.
    """
    settings = get_settings()
    return KubernetesClusterService.connect(settings)


def get_cluster_service() -> KubernetesClusterService:
    """Inject with ``Depends(get_cluster_service)`` in route handlers."""
    settings = get_settings()
    key = settings.kubeconfig_path or "default"
    try:
        return _cluster_service_for_settings(key)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
