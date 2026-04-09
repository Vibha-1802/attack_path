from .state import AgentState
import sys
import os
import time

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__),"..")))

from neo4j_db.neo4j_cli import run_query

async def neo4j_context_step(state:AgentState):
    """Step 2:Get the context beased on the cypher query."""
    start_time = time.time()
    query=state.get("cypher_query")
    if not query or query.lower()=="none":
        return {"neo4j_context":"No Cypher query generated."}

    try:
        results=run_query(query)
        if results:
            context="\n".join([str(record) for record in results])
            print(f"Neo4j Context extract time: {time.time() - start_time:.4f} seconds")
            return {"neo4j_context":f"Neo4j Context:\n{context}"}
        else:
            #print(f"Neo4j Context extract time: {time.time() - start_time:.4f} seconds")
            return {"neo4j_context":"Neo4j query returned no results."}
    except Exception as e:
        return {"neo4j_context":f"Error running Cypher query: {str(e)}"}