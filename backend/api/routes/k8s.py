"""List core Kubernetes objects from the connected cluster (e.g. Minikube)."""

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from kubernetes.client.rest import ApiException

from kube.cluster_service import KubernetesClusterService
from kube.deps import get_cluster_service

router = APIRouter()


def _api_http_exception(exc: ApiException) -> HTTPException:
    status = exc.status
    code = int(status) if status and 100 <= int(status) <= 599 else 502
    body = exc.body
    if isinstance(body, bytes):
        detail = body.decode(errors="replace")
    else:
        detail = exc.reason or str(body)
    return HTTPException(status_code=code, detail=detail)


@router.get("/pods")
def get_pods(
    namespace: Optional[str] = Query(
        None,
        description="If set, only pods in this namespace. If omitted, all namespaces.",
    ),
    cluster: KubernetesClusterService = Depends(get_cluster_service),
) -> Dict[str, Any]:
    try:
        return cluster.list_pods(namespace=namespace)
    except ApiException as exc:
        raise _api_http_exception(exc) from exc


@router.get("/services")
def get_services(
    namespace: Optional[str] = Query(
        None,
        description="If set, only services in this namespace. If omitted, all namespaces.",
    ),
    cluster: KubernetesClusterService = Depends(get_cluster_service),
) -> Dict[str, Any]:
    try:
        return cluster.list_services(namespace=namespace)
    except ApiException as exc:
        raise _api_http_exception(exc) from exc


@router.get("/deployments")
def get_deployments(
    namespace: Optional[str] = Query(
        None,
        description="If set, only deployments in this namespace. If omitted, all namespaces.",
    ),
    cluster: KubernetesClusterService = Depends(get_cluster_service),
) -> Dict[str, Any]:
    try:
        return cluster.list_deployments(namespace=namespace)
    except ApiException as exc:
        raise _api_http_exception(exc) from exc


@router.get("/namespaces")
def get_namespaces(
    cluster: KubernetesClusterService = Depends(get_cluster_service),
) -> Dict[str, Any]:
    try:
        return cluster.list_namespaces()
    except ApiException as exc:
        raise _api_http_exception(exc) from exc
