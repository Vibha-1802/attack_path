from fastapi import APIRouter
from app.controllers.graph_controller import router as graph_controller

router = APIRouter()

router.include_router(graph_controller, prefix="/graph")