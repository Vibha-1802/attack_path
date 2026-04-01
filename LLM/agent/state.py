from typing import TypedDict, Optional

class AgentState(TypedDict):
    question:str
    cypher_query:Optional[str]
    neo4j_context:str
    rag_context:str
    response:str
