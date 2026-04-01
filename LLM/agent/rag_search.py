from .state import AgentState
from .mcp_client import call_mcp_tool

async def rag_mitigation_search(state:AgentState):
    """Step 3: Search vector DB based on question."""
    question=state["question"]
    rag_result=await call_mcp_tool("search_rag",{"query":question[:400]})
    return {"rag_context":rag_result}
