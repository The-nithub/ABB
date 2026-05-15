"""Dependency graph: build node/edge JSON from Kubernetes labels and selectors."""

from graph.engine import build_dependency_graph, node_id

__all__ = ["build_dependency_graph", "node_id"]
