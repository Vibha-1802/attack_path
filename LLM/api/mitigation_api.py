import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__),"..")))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from contextlib import asynccontextmanager
from agent.mcp_client import get_mcp_session,close_mcp_session

from agent.mitigation_agent import run_agent

@asynccontextmanager
async def lifespan(app:FastAPI):
    print("Starting MCP Server")
    try:
        await get_mcp_session()
        print("MCP Server ready!")
    except Exception as e:
        print(f"Failed to start MCP Server:{e}")
    yield
    await close_mcp_session()

app=FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Query(BaseModel): 
    question:str

@app.post("/mitigate")
async def mitigate(q:Query):
    res=await run_agent(q.question)
    return {"response":res}

