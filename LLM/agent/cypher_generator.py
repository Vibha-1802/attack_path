import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__),"..")))

from .state import AgentState
from .mcp_client import call_mcp_tool

async def cypher_generator_step(state:AgentState):
    """Step 1: analyze the question and returns the Cypher query."""
    question=state["question"]
    
    # calling mcp tool to geneate the cypher query based on the user question 
    cypher=await call_mcp_tool("generate_cypher",{"question":question})
    
    if cypher:
        cypher=cypher.strip()
    
    print("Generated Cypher (from MCP):\n",cypher)
    return {"cypher_query": cypher}




