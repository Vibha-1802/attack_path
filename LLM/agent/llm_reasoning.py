import os
import sys
import time
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__),"..")))

from .state import AgentState
from llm.groqllm import llm

async def llm_reasoning_step(state:AgentState):
    """Step 4:LLM reasoning - Final LLM synthesis of the answer."""
    start_time = time.time()
    question=state["question"]
    neo4jCtx=state.get("neo4j_context","")
    ragdata=state.get("rag_context","")
    
    cypher_q=state.get("cypher_query","")
    prompt=f"""You are an elite, highly precise cybersecurity attack graph analyst. Your primary goal is to provide a razor-sharp, exact answer to the user's question.

Context Provided:
---
User Question: 
{question}

Generated Cypher Query (Used to retrieve the Graph Context below):
{cypher_q}

Neo4j Graph Context (Vulnerabilities, Assets, Relationships): 
{neo4jCtx}

Knowledge Base Guidelines (Mitigation Strategies from RAG): 
{ragdata}
---

IMPORTANT RULES:
1. FOCUS DIRECTLY ON THE USER'S QUESTION. Do not summarize massive dumps of unrelated nodes; filter through the Neo4j context and retrieve only what strictly addresses the question.
2. Verify the context against the Cypher Query that generated it. If the Cypher Query returned a massive, unstructured UNION of unrelated relationships, IGNORE irrelevant data and focus only on the entities explicitly requested by the user.
3. If vulnerabilities (CVEs), severity scores (CVSS), users, or specific assets strictly mentioned in the question exist in the context, explicitly reference them.
4. If applicable, provide step-by-step mitigation recommendations based heavily on the Knowledge Base.
5. Do not write filler words. Get straight to the point.
6. Format your output strictly using Markdown (use bullet points for steps, headers for structure) for maximum readability.
7. Do not hallucinate external graph information not present in the context.
8.Greeting Rule
    If input is just a greeting (hi, hello, hey, etc.) or any simple questions:
    - Reply politely and briefly
    - Do NOT query Neo4j or do analysis
    - just reply like this "Hi! How can I help you?"
    - do not add any extra information like i dont have information of neo4j or rag.
    - just reply in single sentence.

 
9.If there is no context from Neo4j or RAG:
    - Reply politely that you cannot find the information in the database.
    - Do NOT query Neo4j or do analysis
    - Return no information available.
    - if the neo4j context has no data, return no information available.
10. if the question is on Updates, Creation or deletion in the database, throw the error that cant mofdify the database ask adminstrator.


Response:"""

    response=llm.invoke(prompt).content
    print(f"Final llm_reasoning agent time: {time.time() - start_time:.4f} seconds")

    return {"response":response}
