from mcp.server.fastmcp import FastMCP
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from mcp_server.tools import search_rag as rag_search
from mcp_server.tools import generate_cypher_query

mcp=FastMCP("DefencePath-Analyzer")

@mcp.tool()
def search_rag(query:str):
    """Search RAG"""
    return rag_search(query)

@mcp.tool()
def generate_cypher(question: str):
    """Generate Cypher query based on user question"""
    return generate_cypher_query(question)

if __name__=="__main__":
    mcp.run()