"""R1: load data/ontology.json and validate it, failing closed on any defect."""

import json
from dataclasses import dataclass
from types import MappingProxyType


class OntologyError(Exception):
    """The ontology file is unreadable, not valid JSON, or not self consistent."""


@dataclass(frozen=True)
class Relation:
    name: str
    subject_types: tuple
    object_types: tuple
    functional: bool


@dataclass(frozen=True)
class Ontology:
    entity_types: tuple
    relations: MappingProxyType  # relation name -> Relation, read only


def _string_list(value, where):
    if not isinstance(value, list) or not value or not all(isinstance(v, str) and v for v in value):
        raise OntologyError("%s must be a non empty list of non empty strings" % where)
    if len(set(value)) != len(value):
        raise OntologyError("%s holds a repeated entry" % where)
    return tuple(value)


def load_ontology(path):
    """Return a validated Ontology, or raise OntologyError. Never returns a partial ontology."""
    try:
        with open(path, encoding="utf-8") as fh:
            raw = json.load(fh)
    except OSError as exc:
        raise OntologyError("cannot read ontology file %s: %s" % (path, exc.strerror or exc)) from None
    except (ValueError, UnicodeDecodeError) as exc:
        raise OntologyError("ontology file %s is not valid JSON: %s" % (path, exc)) from None

    if not isinstance(raw, dict):
        raise OntologyError("ontology root must be a JSON object")
    if "entity_types" not in raw:
        raise OntologyError("ontology lacks the entity_types list")
    if "relations" not in raw:
        raise OntologyError("ontology lacks the relations map")
    entity_types = _string_list(raw["entity_types"], "entity_types")
    declared = set(entity_types)

    rel_map = raw["relations"]
    if not isinstance(rel_map, dict) or not rel_map:
        raise OntologyError("relations must be a non empty JSON object")
    relations = {}
    for name, spec in rel_map.items():
        if not isinstance(spec, dict):
            raise OntologyError("relation %r must be a JSON object" % name)
        subject_types = _string_list(spec.get("subject_types"), "relation %r subject_types" % name)
        object_types = _string_list(spec.get("object_types"), "relation %r object_types" % name)
        for type_name in subject_types + object_types:
            if type_name not in declared:
                raise OntologyError("relation %r names undeclared entity type %r" % (name, type_name))
        functional = spec.get("functional")
        if not isinstance(functional, bool):
            raise OntologyError("relation %r functional flag must be true or false" % name)
        relations[name] = Relation(name, subject_types, object_types, functional)

    return Ontology(entity_types=entity_types, relations=MappingProxyType(relations))
