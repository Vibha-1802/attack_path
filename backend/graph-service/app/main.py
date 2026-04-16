from fastapi import FastAPI
from app.routes.graph_routes import router as graph_routes
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Graph API")

app.include_router(graph_routes)

@app.get("/")
def home():
    return {"message": "API running 🚀"}