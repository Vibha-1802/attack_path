import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from neo4j import GraphDatabase
from configg import NEO4J_PASSWORD, NEO4J_URI, NEO4J_USERNAME

driver=GraphDatabase.driver(NEO4J_URI,auth=(NEO4J_USERNAME,NEO4J_PASSWORD))

def run_query(query,params=None):
    with driver.session() as session:
        res=session.run(query,params or {})
        return [r.data() for r in res]

        