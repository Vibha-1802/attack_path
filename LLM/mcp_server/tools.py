import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from neo4j_db.neo4j_cli import run_query
from rag.retriver import rag_search_tool
from dbschema import schema

def search_rag(query):
    return rag_search_tool(query)

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from llm.groqllm import llm


cypher_prompt = ChatPromptTemplate.from_template("""
You are an expert Neo4j Cypher query generator. Your ONLY job is to output a single, valid Cypher query — nothing else.

## GRAPH SCHEMA (Source of Truth)
{schema}

## USER QUESTION
{question}

## STRICT GENERATION RULES

### Focus on Graph Context Retrieval (Crucial for Mixed Queries)
- The user's question may contain non-graph requests like "mitigation strategy", "how to fix", "explain", or "definitions" (e.g., "Give me the mitigation strategy for crown jewel nodes").
- You MUST IGNORE these non-graph parts. They will be handled by a separate document search (RAG) system.
- Your ONLY job is to fetch the relevant context from the graph. Focus strictly on identifying the mapped nodes, relationships, or properties mentioned in the question (e.g., in the above example, just fetch the "crown jewel nodes").
- Do not attempt to query for conceptual information or text not present in the graph schema.

### Schema Compliance (NON-NEGOTIABLE)
- Use ONLY node labels defined in the schema. Never invent labels.
- Use ONLY relationship types defined in the schema. Never invent relationships.
- Use ONLY property names that exist on the matched label in the schema.
- Match the EXACT direction of relationships as defined in the schema (e.g., (a)-[:REL]->(b) not (b)-[:REL]->(a)).
- If the question references an entity (e.g., a username, ID, or name), map it to the correct node label and property from the schema.

### Query Targeting
- Write the MINIMUM query needed to answer the question — no extra nodes, no extra relationships.
- Filter early: apply WHERE clauses immediately after the relevant MATCH clause.
- RETURN only the properties or values explicitly needed by the question.
- Do NOT use parameters (e.g., $name) or comments. Instead, directly incorporate user-supplied values as literals into the query string (e.g., WHERE n.name = 'rpatel').
- Never use UNION or multiple MATCH chains unless the question explicitly requires combining disjoint paths.

### Output Format
- Output ONLY raw Cypher. No markdown. No ```. No explanation. No preamble.
- End the query with a semicolon.

## SELF-CHECK BEFORE OUTPUT
Before writing the query, mentally verify:
1. Are all labels present in the schema?
2. Are all relationship types present in the schema with correct direction?
3. Are all property names valid for their respective labels?
4. Is the query returning only what is asked?

Cypher:
""")

cypher_chain=(
    {
        "schema":lambda _:schema,
        "question":lambda x:x["question"],
    }
    |cypher_prompt
    |llm
    |StrOutputParser()
)

def generate_cypher_query(question:str)->str:
    cypher=cypher_chain.invoke({"question":question})
    return cypher.strip()
