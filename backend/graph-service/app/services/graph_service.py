from app.db.neo4j_driver import get_driver

# ✅ 1. FULL GRAPH (what you had before)
def get_full_graph(limit=None):
    driver = get_driver()

    query = """
    MATCH (a)-[r]->(b)
    RETURN a, r, b
    """

    if limit:
        query += f" LIMIT {limit}"

    nodes = {}
    edges = []

    with driver.session() as session:
        result = session.run(query)

        for record in result:
            a = record["a"]
            b = record["b"]
            r = record["r"]

            nodes[a.element_id] = {
                "id": a.element_id,
                "labels": list(a.labels),
                "properties": dict(a)
            }

            nodes[b.element_id] = {
                "id": b.element_id,
                "labels": list(b.labels),
                "properties": dict(b)
            }

            edges.append({
                "source": a.element_id,
                "target": b.element_id,
                "type": r.type,
                "properties": dict(r)
            })

    return {
        "nodes": list(nodes.values()),
        "edges": edges,
        "total_nodes": len(nodes),
        "total_edges": len(edges)
    }


# ✅ 2. SHORTEST PATHS (new one)
def get_shortest_paths(limit=None):
    driver = get_driver()

    query = """
    MATCH (target:CrownJewel)
    MATCH (source)
    WHERE source <> target
    MATCH p = shortestPath((source)-[*..10]->(target))
    RETURN p
    """

    if limit:
        query += f" LIMIT {limit}"

    paths = []
    nodes = {}
    edges = []

    with driver.session() as session:
        result = session.run(query)

        for record in result:
            path = record["p"]

            path_nodes = []
            path_rels = []

            for i in range(len(path.nodes)):
                node = path.nodes[i]

                node_id = node.element_id

                nodes[node_id] = {
                    "id": node_id,
                    "labels": list(node.labels),
                    "properties": dict(node)
                }

                path_nodes.append(node_id)

                if i < len(path.relationships):
                    rel = path.relationships[i]
                    next_node = path.nodes[i+1]

                    edges.append({
                        "source": node_id,
                        "target": next_node.element_id,
                        "type": rel.type,
                        "properties": dict(rel)
                    })

                    path_rels.append(rel.type)

            paths.append({
                "nodes": path_nodes,
                "relationships": path_rels
            })

    return {
        "paths": paths,
        "nodes": list(nodes.values()),
        "edges": edges,
        "total_paths": len(paths)
    }