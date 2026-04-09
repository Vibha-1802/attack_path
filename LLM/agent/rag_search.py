from .state import AgentState
from .mcp_client import call_mcp_tool
import time

async def rag_mitigation_search(state:AgentState):
    """Step 3: Search vector DB based on question."""
    start_time = time.time()
    question=state["question"]
    rag_result=await call_mcp_tool("search_rag",{"query":question[:400]})
    print(f"Rag search agent time: {time.time() - start_time:.4f} seconds")
    return {"rag_context":rag_result}
