from fastapi import APIRouter
from typing import Optional
from app.services.graph_service import get_full_graph, get_shortest_paths

router = APIRouter()

# 🔹 OLD (full graph)
@router.get("/full-graph")
def fetch_full_graph(limit: Optional[int] = None):
    return get_full_graph(limit)


# 🔹 NEW (shortest paths)
@router.get("/shortest-paths")
def fetch_shortest_paths(limit: Optional[int] = None):
    return get_shortest_paths(limit)