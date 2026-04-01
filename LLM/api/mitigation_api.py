import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__),"..")))

from fastapi import FastAPI
from pydantic import BaseModel

from agent.mitigation_agent import run_agent

app=FastAPI()

class Query(BaseModel):
    question:str

@app.post("/mitigate")
async def mitigate(q:Query):
    res=await run_agent(q.question)
    return {"response":res}