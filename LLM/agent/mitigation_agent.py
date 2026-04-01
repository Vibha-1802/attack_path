import os
import sys
import asyncio

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__),"..")))

from langgraph.graph import StateGraph, START, END

from .state import AgentState
from .cypher_generator import cypher_generator_step
from .neo4j_context import neo4j_context_step
from .rag_search import rag_mitigation_search
from .llm_reasoning import llm_reasoning_step
from .router import route_question

graph=StateGraph(AgentState)

graph.add_node("Cypher generator",cypher_generator_step)
graph.add_node("Neo4j context",neo4j_context_step)
graph.add_node("RAG mitigation search",rag_mitigation_search)
graph.add_node("LLM reasoning",llm_reasoning_step)

graph.add_conditional_edges(START,route_question)

graph.add_edge("Cypher generator","Neo4j context")
graph.add_edge("Neo4j context","LLM reasoning")
graph.add_edge("RAG mitigation search","LLM reasoning")
graph.add_edge("LLM reasoning",END)

agent=graph.compile()

async def run_agent(question:str):
    result=await agent.ainvoke({"question":question})
    return result.get("response","No response")