"""R3 and R5 write path: curate triples and text contributions into the store.

Every contribution appends exactly one memory record. Only an accepted triple
adds an edge (and any missing node); no step ever changes or removes an edge.
"""

from .store import memory_id_for, utc_timestamp

REQUIRED_TRIPLE_FIELDS = ("subject", "relation", "object")
TYPE_FIELDS = ("subject_type", "object_type")


def check_triple(contributor, triple):
    """Boundary check of the caller's input; raises ValueError naming the bad field."""
    if not isinstance(contributor, str) or not contributor:
        raise ValueError("contributor must be a non empty string")
    if not isinstance(triple, dict):
        raise ValueError("triple must be a dict")
    for key in REQUIRED_TRIPLE_FIELDS:
        if not isinstance(triple.get(key), str) or not triple[key]:
            raise ValueError("triple field %s must be a non empty string" % key)
    for key in TYPE_FIELDS:
        if triple.get(key) is not None and not isinstance(triple[key], str):
            raise ValueError("triple field %s must be a string when given" % key)


def _node_type(nodes, name):
    value = nodes.get(name)
    if value is None:
        return None
    return value if isinstance(value, str) else value["type"]


def _validate(state, ontology, triple):
    """Run the R3 checks in order. Return (outcome, reason, refers_to)."""
    nodes, edges = state["nodes"], state["edges"]
    subject, relation, obj = triple["subject"], triple["relation"], triple["object"]
    given = {"subject": triple.get("subject_type"), "object": triple.get("object_type")}
    stored = {"subject": _node_type(nodes, subject), "object": _node_type(nodes, obj)}

    # Step 1: structure.
    rel = ontology.relations.get(relation)
    if rel is None:
        return "quarantined_violation", "UNKNOWN_RELATION", None
    for end in ("subject", "object"):
        if given[end] is not None and given[end] not in ontology.entity_types:
            return "quarantined_violation", "UNKNOWN_ENTITY_TYPE", None
        if given[end] is None and stored[end] is None:
            return "quarantined_violation", "UNKNOWN_ENTITY_TYPE", None

    # Step 2: allowed pair, then agreement with stored types.
    effective = {end: given[end] if given[end] is not None else stored[end] for end in given}
    if effective["subject"] not in rel.subject_types or effective["object"] not in rel.object_types:
        return "quarantined_violation", "RELATION_NOT_ALLOWED", None
    for end in ("subject", "object"):
        if given[end] is not None and stored[end] is not None and given[end] != stored[end]:
            return "quarantined_violation", "TYPE_MISMATCH", None
    # A name identifies one entity: a self reference cannot carry two types.
    if subject == obj and effective["subject"] != effective["object"]:
        return "quarantined_violation", "TYPE_MISMATCH", None

    # Step 3: exact repeat.
    for edge in edges:
        if (edge["subject"], edge["relation"], edge["object"]) == (subject, relation, obj):
            return "duplicate", None, edge["memory_id"]

    # Step 4: functional conflict.
    if rel.functional:
        for edge in edges:
            if edge["subject"] == subject and edge["relation"] == relation and edge["object"] != obj:
                return "quarantined_conflict", "FUNCTIONAL_CONFLICT", edge["memory_id"]

    return "accepted", None, None


def apply_triple(state, ontology, contributor, triple, source_memory_id=None):
    """Curate one triple into the in memory state and return the R3 result object."""
    check_triple(contributor, triple)
    memory_id = memory_id_for(len(state["memories"]) + 1)
    timestamp = utc_timestamp()
    outcome, reason, refers_to = _validate(state, ontology, triple)

    record = {"memory_id": memory_id, "contributor": contributor, "timestamp": timestamp,
              "kind": "triple", "payload": dict(triple), "outcome": outcome}
    result = {"memory_id": memory_id, "outcome": outcome}
    if reason is not None:
        record["reason"] = result["reason"] = reason
    if refers_to is not None:
        record["refers_to"] = result["refers_to"] = refers_to
    if source_memory_id is not None:
        record["source_memory_id"] = source_memory_id
    state["memories"].append(record)

    if outcome == "accepted":
        for name, type_key in ((triple["subject"], "subject_type"), (triple["object"], "object_type")):
            if name not in state["nodes"]:
                state["nodes"][name] = {"type": triple[type_key]}
        state["edges"].append({"subject": triple["subject"], "relation": triple["relation"],
                               "object": triple["object"], "memory_id": memory_id,
                               "contributor": contributor, "timestamp": timestamp})
    return result


def contribute_triple(store, ontology, contributor, triple):
    """R3: contribute one explicit triple; returns {"memory_id", "outcome"[, "reason"][, "refers_to"]}."""
    check_triple(contributor, triple)
    with store.transaction() as state:
        return apply_triple(state, ontology, contributor, triple)


def contribute_text(store, ontology, contributor, text, extractor):
    """R5: extract candidates from text, record one text memory, then curate each candidate via R3."""
    if not isinstance(contributor, str) or not contributor:
        raise ValueError("contributor must be a non empty string")
    if not isinstance(text, str) or not text:
        raise ValueError("text must be a non empty string")

    # The extractor may call the network; run it before taking the store lock.
    extraction = extractor(text)
    error = extraction.extraction_error
    candidates = list(extraction.candidates) if error is None else []

    with store.transaction() as state:
        text_id = memory_id_for(len(state["memories"]) + 1)
        record = {"memory_id": text_id, "contributor": contributor, "timestamp": utc_timestamp(),
                  "kind": "text", "payload": {"text": text},
                  "outcome": "extracted" if error is None else "extraction_failed",
                  "model": extraction.model, "raw_output": extraction.raw_output,
                  "extraction_error": error, "dropped": extraction.dropped,
                  "candidate_memory_ids": []}
        if extraction.http_status is not None:
            record["http_status"] = extraction.http_status
        state["memories"].append(record)

        results = []
        for candidate in candidates:
            outcome = apply_triple(state, ontology, contributor, candidate, source_memory_id=text_id)
            record["candidate_memory_ids"].append(outcome["memory_id"])
            results.append(dict({"triple": dict(candidate)}, **outcome))

    return {"memory_id": text_id, "model": extraction.model, "raw_output": extraction.raw_output,
            "extraction_error": error, "candidates": results}
