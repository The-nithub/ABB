"""Build a dependency graph (nodes + edges) from Kubernetes labels and selectors."""

from __future__ import annotations

from itertools import combinations
from typing import Any, Dict, List, Set, Tuple


def node_id(kind: str, namespace: str, name: str) -> str:
    """Stable id for cytoscape-style clients: ``kind:namespace:name``."""
    return f"{kind}:{namespace}:{name}"


def _selector_matches_labels(labels: Dict[str, str], selector: Dict[str, str]) -> bool:
    """True if every ``selector`` key/value exists on ``labels`` (Kubernetes semantics)."""
    if not selector:
        return False
    for key, val in selector.items():
        if labels.get(key) != val:
            return False
    return True


def build_dependency_graph(inputs: Dict[str, Any]) -> Dict[str, Any]:
    """
    Expects ``inputs`` from ``KubernetesClusterService.load_dependency_graph_inputs``.

    Edges (directed unless noted):
    - Service -> Pod ``selects`` (service ``spec.selector`` matches pod labels)
    - Deployment -> Pod ``matches_selector`` (deployment pod template selector)
    - Deployment -> Service ``templates_match_service`` (pod template labels satisfy service selector)
    - Pod -> Pod ``same_app_label`` (shared ``app`` label in same namespace; one edge per pair, ``source`` < ``target``)
    """
    pods: List[Dict[str, Any]] = list(inputs.get("pods") or [])
    services: List[Dict[str, Any]] = list(inputs.get("services") or [])
    deployments: List[Dict[str, Any]] = list(inputs.get("deployments") or [])

    nodes: Dict[str, Dict[str, str]] = {}
    edges: List[Dict[str, str]] = []
    seen_edges: Set[Tuple[str, str, str]] = set()

    def add_node(kind: str, namespace: str, name: str) -> str:
        n_id = node_id(kind, namespace, name)
        if n_id not in nodes:
            nodes[n_id] = {
                "id": n_id,
                "kind": kind,
                "name": name,
                "namespace": namespace,
            }
        return n_id

    def add_edge(source: str, target: str, relation: str) -> None:
        key = (source, target, relation)
        if key in seen_edges:
            return
        seen_edges.add(key)
        edges.append({"source": source, "target": target, "relation": relation})

    for p in pods:
        add_node("Pod", p["namespace"], p["name"])
    for s in services:
        add_node("Service", s["namespace"], s["name"])
    for d in deployments:
        add_node("Deployment", d["namespace"], d["name"])

    # --- Service traffic: selector -> pod labels (same namespace)
    for s in services:
        selector = s.get("selector") or {}
        if not selector:
            continue
        s_id = node_id("Service", s["namespace"], s["name"])
        for p in pods:
            if p["namespace"] != s["namespace"]:
                continue
            if _selector_matches_labels(p.get("labels") or {}, selector):
                p_id = node_id("Pod", p["namespace"], p["name"])
                add_edge(s_id, p_id, "selects")

    # --- Deployment replica set: deployment selector -> pod labels
    for d in deployments:
        dep_sel = d.get("selector_match_labels") or {}
        if not dep_sel:
            continue
        d_id = node_id("Deployment", d["namespace"], d["name"])
        for p in pods:
            if p["namespace"] != d["namespace"]:
                continue
            if _selector_matches_labels(p.get("labels") or {}, dep_sel):
                p_id = node_id("Pod", p["namespace"], p["name"])
                add_edge(d_id, p_id, "matches_selector")

    # --- Map workloads to services: pod template labels must satisfy the service selector
    for d in deployments:
        tpl_labels = d.get("template_labels") or {}
        if not tpl_labels:
            continue
        d_id = node_id("Deployment", d["namespace"], d["name"])
        for s in services:
            if s["namespace"] != d["namespace"]:
                continue
            selector = s.get("selector") or {}
            if not selector:
                continue
            if _selector_matches_labels(tpl_labels, selector):
                s_id = node_id("Service", s["namespace"], s["name"])
                add_edge(d_id, s_id, "templates_match_service")

    # --- Pod grouping: common ``app`` label (optional but useful on Minikube demos)
    groups: Dict[Tuple[str, str], List[Dict[str, Any]]] = {}
    for p in pods:
        app = (p.get("labels") or {}).get("app")
        if not app:
            continue
        key = (p["namespace"], app)
        groups.setdefault(key, []).append(p)

    for group in groups.values():
        if len(group) < 2:
            continue
        for a, b in combinations(group, 2):
            id_a = node_id("Pod", a["namespace"], a["name"])
            id_b = node_id("Pod", b["namespace"], b["name"])
            lo, hi = sorted((id_a, id_b))
            add_edge(lo, hi, "same_app_label")

    return {"nodes": list(nodes.values()), "edges": edges}
