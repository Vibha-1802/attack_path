from fastapi import APIRouter
from typing import Optional
from app.services.graph_service import get_paths

router = APIRouter()

@router.get("/paths")
def fetch_paths(limit: Optional[int] = None):
    return {
        "paths": get_paths(limit)
    }