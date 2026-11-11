"""R6: deterministic, cited queries over accepted edges. No generated prose."""

from collections import deque

from .store import memory_number


class EntityNotFound(Exception):
    """A query named an entity that is not a node."""

    def __init__(self, name):
        super().__init__("entity %r is not in the graph" % name)
        self.name = name


def _fact(edge):
    return {key: edge[key] for key in ("subject", "relation", "object", "memory_id", "contributor", "timestamp")}


def _sorted_edges(state):
    return sorted(state["edges"], key=lambda e: memory_number(e["memory_id"]))


def _require(state, *names):
    for name in names:
        if name not in state["nodes"]:
            raise EntityNotFound(name)


def _node_type(value):
    return value if isinstance(value, str) else value["type"]


def dossier(store, name):
    state = store.read()
    _require(state, name)
    facts = [_fact(e) for e in _sorted_edges(state) if name in (e["subject"], e["object"])]
    return {"entity": {"name": name, "type": _node_type(state["nodes"][name])}, "facts": facts}


def path(store, from_name, to_name):
    """Breadth first search over accepted edges in either direction, neighbours in ascending memory id."""
    state = store.read()
    _require(state, from_name, to_name)
    if from_name == to_name:
        return {"found": True, "entities": [from_name], "edges": []}

    adjacency = {}
    for edge in _sorted_edges(state):
        if edge["subject"] == edge["object"]:
            continue
        adjacency.setdefault(edge["subject"], []).append((edge["object"], edge))
        adjacency.setdefault(edge["object"], []).append((edge["subject"], edge))

    parent = {from_name: None}
    queue = deque([from_name])
    while queue and to_name not in parent:
        current = queue.popleft()
        for neighbour, edge in adjacency.get(current, []):
            if neighbour not in parent:
                parent[neighbour] = (current, edge)
                queue.append(neighbour)
    if to_name not in parent:
        return {"found": False, "result": "NO_PATH"}

    entities, edges = [to_name], []
    while parent[entities[-1]] is not None:
        previous, edge = parent[entities[-1]]
        edges.append(_fact(edge))
        entities.append(previous)
    entities.reverse()
    edges.reverse()
    return {"found": True, "entities": entities, "edges": edges}


def ask(store, entity, relation):
    state = store.read()
    _require(state, entity)
    facts = [_fact(e) for e in _sorted_edges(state) if e["subject"] == entity and e["relation"] == relation]
    return {"entity": entity, "relation": relation, "facts": facts}
