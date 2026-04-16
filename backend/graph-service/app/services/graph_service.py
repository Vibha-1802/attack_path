from app.db.neo4j_driver import get_driver

def get_paths(limit=None):
    driver = get_driver()

    query = """
    MATCH (a)-[r]->(b)
    RETURN a, r, b
    """ + (f" LIMIT {limit}" if limit else "")

    results = []

    with driver.session() as session:
        data = session.run(query)

        for record in data:
            a = record["a"]
            b = record["b"]
            r = record["r"]

            results.append({
                "source": {
                    "id": a.element_id,
                    "label": list(a.labels),
                    "properties": dict(a)
                },
                "target": {
                    "id": b.element_id,
                    "label": list(b.labels),
                    "properties": dict(b)
                },
                "relationship": {
                    "type": r.type,
                    "properties": dict(r)
                }
            })

    return results