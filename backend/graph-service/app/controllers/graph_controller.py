from fastapi import APIRouter
from typing import Optional
from app.services.graph_service import get_full_graph, get_shortest_paths ,get_longest_paths,get_vulnerability_paths, get_schema,get_shortest_paths_between_nodes,get_longest_paths_between_nodes,get_shortest_to_crown,get_longest_to_crown

router = APIRouter()

@router.get("/full-graph")
def fetch_full_graph(limit: Optional[int] = None):
    return get_full_graph(limit)


@router.get("/shortest-paths")
def fetch_shortest_paths(limit: Optional[int] = None):
    return get_shortest_paths(limit)

@router.get("/longest-paths")
def fetch_longest_paths(limit: Optional[int] = None):
    return get_longest_paths(limit)

@router.get("/vulnerability-paths")
def fetch_vulnerability_paths(limit: Optional[int] = None):
    return get_vulnerability_paths(limit)

from app.services.graph_service import get_schema

@router.get("/schema")
def fetch_schema():
    return get_schema()

@router.get("/shortest-between")
def shortest_between(start_node: str, end_node: str, limit: Optional[int] = None):
    return get_shortest_paths_between_nodes(start_node, end_node, limit)


@router.get("/longest-between")
def longest_between(start_node: str, end_node: str, limit: Optional[int] = None):
    return get_longest_paths_between_nodes(start_node, end_node, limit)

@router.get("/shortest-to-crown")
def shortest_to_crown(start_node: str, limit: Optional[int] = None):
    return get_shortest_to_crown(start_node, limit)


@router.get("/longest-to-crown")
def longest_to_crown(start_node: str, limit: Optional[int] = None):
    return get_longest_to_crown(start_node, limit)