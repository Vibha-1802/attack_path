from app.db.neo4j_driver import get_driver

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

def get_longest_paths(limit=None):
    driver = get_driver()

    query = """
    MATCH (target:CrownJewel)
    MATCH (source)
    WHERE source <> target
    MATCH p = (source)-[*..10]->(target)
    WITH p, length(p) AS path_length
    ORDER BY path_length DESC
    RETURN p, path_length
    """ + (f" LIMIT {limit}" if limit else "")

    paths = []
    nodes_dict = {}
    edges = []

    with driver.session() as session:
        result = session.run(query)

        for record in result:
            path = record["p"]
            length = record["path_length"]

            path_nodes = []
            path_rels = []

            for i in range(len(path.nodes)):
                node = path.nodes[i]
                node_id = node.element_id
                
                nodes_dict[node_id] = {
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
                "length": length,
                "nodes": path_nodes,
                "relationships": path_rels
            })

    return {
        "paths": paths,
        "nodes": list(nodes_dict.values()),
        "edges": edges,
        "total_paths": len(paths)
    }
    
def get_vulnerability_paths(limit=None):
    driver = get_driver()

    query = """
    MATCH (target:CrownJewel)
    MATCH (source)
    WHERE source <> target
    MATCH p = (source)-[*..10]->(target)
    WITH p,
         [n IN nodes(p) WHERE n.cve_id IS NOT NULL] AS vulnerabilities
    WHERE size(vulnerabilities) > 0
    RETURN p, vulnerabilities
    """

    if limit:
        query += f" LIMIT {limit}"

    paths = []
    nodes_dict = {}
    edges = []

    with driver.session() as session:
        result = session.run(query)

        for record in result:
            path = record["p"]
            vulns = record["vulnerabilities"]

            path_nodes = []
            path_rels = []

            for i in range(len(path.nodes)):
                node = path.nodes[i]
                node_id = node.element_id

                nodes_dict[node_id] = {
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
                "relationships": path_rels,
                "vulnerabilities": [
                    dict(v.items()) for v in vulns
                ]
            })

    return {
        "paths": paths,
        "nodes": list(nodes_dict.values()),
        "edges": edges,
        "total_paths": len(paths)
    }
    
    
def get_schema():
    driver = get_driver()

    query = "CALL db.schema.visualization()"

    nodes = []
    edges = []

    with driver.session() as session:
        result = session.run(query)

        for record in result:
            db_nodes = record["nodes"]
            db_rels = record["relationships"]

            for node in db_nodes:
                nodes.append({
                    "id": node.id,
                    "labels": list(node.labels)
                })

            for rel in db_rels:
                edges.append({
                    "source": rel.start_node.id,
                    "target": rel.end_node.id,
                    "type": rel.type
                })

    return {
        "nodes": nodes,
        "edges": edges
    }

def process_path(path, nodes_dict, edges, edge_set):
    path_nodes = []
    path_rels = []

    for i in range(len(path.nodes)):
        node = path.nodes[i]
        node_id = node.element_id

        nodes_dict[node_id] = {
            "id": node_id,
            "labels": list(node.labels),
            "properties": dict(node)
        }

        path_nodes.append(node_id)

        if i < len(path.relationships):
            rel = path.relationships[i]
            next_node = path.nodes[i + 1]

            edge_key = (node_id, next_node.element_id, rel.type)

            if edge_key not in edge_set:
                edge_set.add(edge_key)
                edges.append({
                    "source": node_id,
                    "target": next_node.element_id,
                    "type": rel.type,
                    "properties": dict(rel)
                })

            path_rels.append(rel.type)

    return path_nodes, path_rels

def get_shortest_paths_between_nodes(start_node, end_node, limit=None):
    driver = get_driver()

    query = """
    MATCH (start) WHERE elementId(start) = $start_node
    MATCH (end) WHERE elementId(end) = $end_node
    MATCH p = allShortestPaths((start)-[*..10]->(end))
    RETURN p, length(p) AS path_length
    """

    if limit:
        query += " LIMIT $limit"

    nodes_dict = {}
    edges = []
    edge_set = set()
    paths = []

    with driver.session() as session:
        result = session.run(query, start_node=start_node, end_node=end_node, limit=limit)

        for record in result:
            path = record["p"]

            path_nodes, path_rels = process_path(path, nodes_dict, edges, edge_set)

            paths.append({
                "length": record["path_length"],
                "nodes": path_nodes,
                "relationships": path_rels
            })

    return {
        "paths": paths,
        "nodes": list(nodes_dict.values()),
        "edges": edges,
        "total_paths": len(paths)
    }

def get_longest_paths_between_nodes(start_node, end_node, limit=None):
    driver = get_driver()

    query = """
    MATCH (start) WHERE elementId(start) = $start_node
    MATCH (end) WHERE elementId(end) = $end_node
    MATCH p = (start)-[*..10]->(end)
    WITH p, length(p) AS path_length
    ORDER BY path_length DESC
    RETURN p, path_length
    """

    if limit:
        query += " LIMIT $limit"

    nodes_dict = {}
    edges = []
    edge_set = set()
    paths = []

    with driver.session() as session:
        result = session.run(query, start_node=start_node, end_node=end_node, limit=limit)

        for record in result:
            path = record["p"]

            path_nodes, path_rels = process_path(path, nodes_dict, edges, edge_set)

            paths.append({
                "length": record["path_length"],
                "nodes": path_nodes,
                "relationships": path_rels
            })

    return {
        "paths": paths,
        "nodes": list(nodes_dict.values()),
        "edges": edges,
        "total_paths": len(paths)
    }


def get_shortest_to_crown(start_node, limit=None):
    driver = get_driver()

    query = """
    MATCH (start) WHERE elementId(start) = $start_node
    MATCH (target:CrownJewel)
    MATCH p = allShortestPaths((start)-[*..10]->(target))
    RETURN p, length(p) AS path_length
    """

    if limit:
        query += " LIMIT $limit"

    nodes_dict = {}
    edges = []
    edge_set = set()
    paths = []

    with driver.session() as session:
        result = session.run(query, start_node=start_node, limit=limit)

        for record in result:
            path = record["p"]

            path_nodes, path_rels = process_path(path, nodes_dict, edges, edge_set)

            paths.append({
                "length": record["path_length"],
                "nodes": path_nodes,
                "relationships": path_rels
            })

    return {
        "paths": paths,
        "nodes": list(nodes_dict.values()),
        "edges": edges,
        "total_paths": len(paths)
    }


from collections import defaultdict

def get_longest_to_crown(start_node, limit=None):
    driver = get_driver()

    query = """
    MATCH (start) WHERE elementId(start) = $start_node
    MATCH (target:CrownJewel)
    MATCH p = (start)-[*..10]->(target)
    RETURN p, length(p) AS path_length, elementId(target) AS target_id
    ORDER BY path_length DESC
    """

    grouped = defaultdict(list)
    nodes_dict = {}
    edges = []
    edge_set = set()

    with driver.session() as session:
        result = session.run(query, start_node=start_node)

        for record in result:
            target_id = record["target_id"]

            if limit and len(grouped[target_id]) >= limit:
                continue

            path = record["p"]

            path_nodes, path_rels = process_path(path, nodes_dict, edges, edge_set)

            grouped[target_id].append({
                "length": record["path_length"],
                "nodes": path_nodes,
                "relationships": path_rels
            })

    final_paths = []
    for p in grouped.values():
        final_paths.extend(p)

    return {
        "paths": final_paths,
        "nodes": list(nodes_dict.values()),
        "edges": edges,
        "total_paths": len(final_paths)
    }