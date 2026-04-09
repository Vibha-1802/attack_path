import os
import sys
import time
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from .state import AgentState
from llm.groqllm import llm
from pydantic import BaseModel, Field

class RouteDecision(BaseModel):
    destination: str = Field(
        description="The destination to route the question to. Must be 'database', 'rag', 'both', or 'llm'."
    )

def route_question(state:AgentState)->list[str]:
    """Analyze the question and route it to 'database' (Cypher), 'rag', or 'both'."""
    start_time=time.time()
    question=state["question"]
    prompt=f"""You are a query router analyzing a user's question for a cybersecurity system.
    
Based on the question, determine where it should be routed:
- Route to 'database' if the question asks about specific assets, users, IP addresses, vulnerabilities, networks, or relationships in the graph (e.g., 'Is there a user named admin?', 'Show me all CVEs', 'What is connected to this IP?').
- Route to 'rag' if the question asks for general definitions, mitigation strategies, security guidelines, or concepts (e.g., 'What is mitigation?', 'How do I secure an Apache server?', 'Guidelines for password policies').
- Route to 'both' if the question asks for BOTH specific graph assets AND general mitigation strategies (e.g., 'Show me user x and how to mitigate their vulnerabilities', 'Show me all crown jewels and how to secure them').
- Route to 'llm' if the question is a greeting or a simple question that does not require any database or rag search. If the question is on Updates, Creation or deletion in the database, throw the error that cant mofdify the database and route to llm.
User Question: {question}"""
    
    structured_llm=llm.with_structured_output(RouteDecision)
    try:
        decision=structured_llm.invoke(prompt)
        dest=decision.destination.lower()
    except Exception as e:
        dest="both"
        
    print(f"ROUTING DECISION: {dest}")
    print(f"Roter decision agent time: {time.time() - start_time:.4f} seconds")

    if dest=="rag":
        return ["RAG mitigation search"]
    elif dest=="database":
        return ["Cypher generator"]
    elif dest=="both":
        return ["Cypher generator","RAG mitigation search"]
    elif dest=="llm":
        return ["LLM reasoning"]
