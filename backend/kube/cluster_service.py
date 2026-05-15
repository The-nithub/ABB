"""Read-only access to common Kubernetes resources for the local cluster."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from kubernetes import client, config
from kubernetes.client import AppsV1Api, CoreV1Api, V1Container, V1Deployment, V1Pod, V1Service

from config.settings import Settings


class KubernetesClusterService:
    """Thin wrapper around the official Kubernetes client with small JSON-friendly dicts."""

    def __init__(self, core: CoreV1Api, apps: AppsV1Api) -> None:
        self._core = core
        self._apps = apps

    @classmethod
    def connect(cls, settings: Settings) -> "KubernetesClusterService":
        """Load kubeconfig (default: current kubectl context, e.g. minikube)."""
        try:
            if settings.kubeconfig_path:
                config.load_kube_config(config_file=settings.kubeconfig_path)
            else:
                config.load_kube_config()
        except config.ConfigException as exc:
            raise RuntimeError(
                "Could not load kubeconfig. Start your cluster (e.g. `minikube start`) "
                "or set KUBECONFIG_PATH in `.env`."
            ) from exc

        api_client = client.ApiClient()
        return cls(core=CoreV1Api(api_client), apps=AppsV1Api(api_client))

    def list_namespaces(self) -> Dict[str, Any]:
        resp = self._core.list_namespace()
        items: List[Dict[str, Any]] = []
        for ns in resp.items or []:
            md = ns.metadata
            st = ns.status
            items.append(
                {
                    "name": md.name if md else None,
                    "uid": md.uid if md else None,
                    "phase": st.phase if st else None,
                }
            )
        return {"count": len(items), "items": items}

    def list_pods(self, namespace: Optional[str] = None) -> Dict[str, Any]:
        if namespace:
            resp = self._core.list_namespaced_pod(namespace)
        else:
            resp = self._core.list_pod_for_all_namespaces()
        items = [_pod_dict(p) for p in (resp.items or [])]
        return {"count": len(items), "items": items}

    def list_services(self, namespace: Optional[str] = None) -> Dict[str, Any]:
        if namespace:
            resp = self._core.list_namespaced_service(namespace)
        else:
            resp = self._core.list_service_for_all_namespaces()
        items = [_service_dict(s) for s in (resp.items or [])]
        return {"count": len(items), "items": items}

    def list_deployments(self, namespace: Optional[str] = None) -> Dict[str, Any]:
        if namespace:
            resp = self._apps.list_namespaced_deployment(namespace)
        else:
            resp = self._apps.list_deployment_for_all_namespaces()
        items = [_deployment_dict(d) for d in (resp.items or [])]
        return {"count": len(items), "items": items}

    def load_dependency_graph_inputs(self, namespace: Optional[str] = None) -> Dict[str, Any]:
        """
        Lightweight snapshot for the dependency graph: labels and selectors only.

        ``match_expressions`` on deployments/services are ignored (match_labels only).
        """
        if namespace:
            pods_resp = self._core.list_namespaced_pod(namespace)
            svc_resp = self._core.list_namespaced_service(namespace)
            dep_resp = self._apps.list_namespaced_deployment(namespace)
        else:
            pods_resp = self._core.list_pod_for_all_namespaces()
            svc_resp = self._core.list_service_for_all_namespaces()
            dep_resp = self._apps.list_deployment_for_all_namespaces()

        pods: List[Dict[str, Any]] = []
        for pod in pods_resp.items or []:
            md = pod.metadata
            if not md or not md.name or not md.namespace:
                continue
            pods.append(
                {
                    "namespace": md.namespace,
                    "name": md.name,
                    "labels": dict(md.labels or {}),
                }
            )

        services: List[Dict[str, Any]] = []
        for svc in svc_resp.items or []:
            md = svc.metadata
            spec = svc.spec or client.V1ServiceSpec()
            if not md or not md.name or not md.namespace:
                continue
            services.append(
                {
                    "namespace": md.namespace,
                    "name": md.name,
                    "selector": dict(spec.selector or {}),
                    "type": spec.type,
                }
            )

        deployments: List[Dict[str, Any]] = []
        for dep in dep_resp.items or []:
            md = dep.metadata
            spec = dep.spec or client.V1DeploymentSpec()
            if not md or not md.name or not md.namespace:
                continue
            sel = spec.selector
            match_labels = dict(sel.match_labels or {}) if sel else {}
            tpl = spec.template
            tpl_labels = dict(tpl.metadata.labels or {}) if tpl and tpl.metadata else {}
            deployments.append(
                {
                    "namespace": md.namespace,
                    "name": md.name,
                    "selector_match_labels": match_labels,
                    "template_labels": tpl_labels,
                }
            )

        return {"pods": pods, "services": services, "deployments": deployments}


def _pod_dict(pod: V1Pod) -> Dict[str, Any]:
    md = pod.metadata
    spec = pod.spec or client.V1PodSpec()
    st = pod.status or client.V1PodStatus()

    containers: List[Dict[str, Any]] = []
    for c in spec.containers or []:
        containers.append(_container_dict(c))

    restarts = 0
    ready = 0
    total = 0
    for cs in st.container_statuses or []:
        total += 1
        restarts += cs.restart_count or 0
        if cs.ready:
            ready += 1

    return {
        "name": md.name if md else None,
        "namespace": md.namespace if md else None,
        "uid": md.uid if md else None,
        "phase": st.phase,
        "node": spec.node_name,
        "start_time": st.start_time.isoformat() if st.start_time else None,
        "restarts": restarts,
        "ready": f"{ready}/{total}" if total else None,
        "containers": containers,
    }


def _container_dict(container: V1Container) -> Dict[str, Any]:
    return {
        "name": container.name,
        "image": container.image,
    }


def _service_dict(svc: V1Service) -> Dict[str, Any]:
    md = svc.metadata
    spec = svc.spec or client.V1ServiceSpec()
    st = svc.status or client.V1ServiceStatus()

    ports: List[Dict[str, Any]] = []
    for p in spec.ports or []:
        ports.append(
            {
                "name": p.name,
                "port": p.port,
                "protocol": p.protocol,
                "target_port": str(p.target_port) if p.target_port is not None else None,
            }
        )

    return {
        "name": md.name if md else None,
        "namespace": md.namespace if md else None,
        "uid": md.uid if md else None,
        "type": spec.type,
        "cluster_ip": spec.cluster_ip,
        "ports": ports,
        "selector": spec.selector or {},
        "load_balancer": _ingress_hosts(st.load_balancer) if st.load_balancer else [],
    }


def _ingress_hosts(lb: Optional[client.V1LoadBalancerStatus]) -> List[str]:
    hosts: List[str] = []
    for ing in lb.ingress or []:
        if ing.ip:
            hosts.append(ing.ip)
        if ing.hostname:
            hosts.append(ing.hostname)
    return hosts


def _deployment_dict(dep: V1Deployment) -> Dict[str, Any]:
    md = dep.metadata
    spec = dep.spec or client.V1DeploymentSpec()
    st = dep.status or client.V1DeploymentStatus()

    images: List[str] = []
    for c in (spec.template.spec.containers if spec.template and spec.template.spec else []) or []:
        if c.image:
            images.append(c.image)

    return {
        "name": md.name if md else None,
        "namespace": md.namespace if md else None,
        "uid": md.uid if md else None,
        "replicas": spec.replicas,
        "ready_replicas": st.ready_replicas,
        "available_replicas": st.available_replicas,
        "updated_replicas": st.updated_replicas,
        "images": images,
    }
