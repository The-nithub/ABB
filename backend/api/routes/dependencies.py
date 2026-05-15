"""Dependency graph API."""

from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, Query
from kubernetes.client.rest import ApiException

from api.routes.k8s import _api_http_exception
from graph.engine import build_dependency_graph
from kube.cluster_service import KubernetesClusterService
from kube.deps import get_cluster_service

router = APIRouter()


@router.get("/dependencies")
def get_dependencies(
    namespace: Optional[str] = Query(
        None,
        description="If set, graph is built only from this namespace. If omitted, the whole cluster.",
    ),
    cluster: KubernetesClusterService = Depends(get_cluster_service),
) -> Dict[str, Any]:
    try:
        inputs = cluster.load_dependency_graph_inputs(namespace=namespace)
        return build_dependency_graph(inputs)
    except ApiException as exc:
        raise _api_http_exception(exc) from exc
