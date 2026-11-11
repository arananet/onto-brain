# OntoBrain

![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue) ![License Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-green) ![OpenSpec](https://img.shields.io/badge/OpenSpec-specs-orange)

> "OntoBrain is a brain mimic for a corporate corpus: an ontology curated memory that lives as a relationship graph, which agents contribute to and query."

## What it is

OntoBrain stores what a company knows as a graph of entities and facts. The entities are people, teams, projects, documents, decisions and concepts. The facts are typed relations between them. An explicit ontology says which relations may exist between which types, and the ontology curates every contribution before it can touch the graph.

Agents contribute in two ways: as explicit triples, or as free text that an extractor turns into candidate triples. Either way, the same curation path decides. A contribution the ontology forbids, or one that contradicts a functional fact already accepted, is quarantined with a machine readable reason. Nothing is ever silently overwritten, and every accepted fact keeps its provenance: who contributed it, in which memory record, and when.

## How it works

- **Ontology**: data/ontology.json declares the entity types and relation types, each relation with its allowed subject and object types and a functional flag. The ontology validates itself on load and fails closed on an undeclared type.
- **Memory graph**: one JSON store holds every contribution as a memory record (accepted or not), the entity nodes, and the accepted edges with their provenance.
- **Curation**: validation runs in a fixed order, structure first, allowed pair second, functional conflict third. Quarantined contributions are listed with their reasons and never mutate the graph.
- **Extraction**: free text goes through an extractor interface. The live extractor calls a Cloudflare Workers AI free model through the AI Gateway; the test suite uses a deterministic fake.
- **Query**: an entity dossier with cited facts, a path between two entities, and an ask endpoint for one entity and relation. Deterministic answers only; no generated prose in v1.

## Quickstart

From the repository root:

```bash
PYTHONPATH=src python3 -m onto_brain.server
```

The server loads the ontology, seeds the store from data/seed.json on first run, and serves the JSON API on port 8765. Use `--store PATH` (or ONTOBRAIN_STORE) for the store file and `--port PORT` (or ONTOBRAIN_PORT) for the port. Free text contributions (POST /contribute/text) call Workers AI through the AI Gateway and read CF_AIG_TOKEN and ONTOBRAIN_GATEWAY_BASE from the environment. Contribute a fact:

```bash
curl -s -X POST localhost:8765/contribute/triple -d '{"contributor":"agent-1","subject":"Ana Ruiz","subject_type":"Person","relation":"works_on","object":"Apollo","object_type":"Project"}'
```

Run the tests:

```bash
python3 -m unittest discover -s tests -v
```

## Project layout

| Path | What it holds |
|---|---|
| src/ | The onto_brain package: ontology, store, curation, extraction, queries, server |
| data/ | ontology.json, the relation and type contract; seed.json, the fictional seed company |
| tests/ | The scenario suite mapped to the spec (S1 to S6) |
| .openspec/specs/ | The specs every change starts from |
| brain/ | Project principles, glossary and decisions |

## Contributing

Every change starts with a spec under .openspec/specs/ (OpenSpec). Write the spec, write tests that map to its scenarios, then implement. Keep runtime code on the Python standard library only.

## Documentation

| Document | What it covers |
|---|---|
| [.openspec/specs/onto-brain/spec.md](.openspec/specs/onto-brain/spec.md) | The v1 spec: ontology, curation, extraction, query and the S1 to S6 scenarios |
| [OPERATOR-NOTES.md](OPERATOR-NOTES.md) | How this project is wired to the ANVIL factory line and how the first run is fired |
| [brain/project.md](brain/project.md) | Principles and project context |

## License

[Apache 2.0](LICENSE)

Copyright Eduardo Arana

---

## Developer

Eduardo Arana

## Support this with a ko-fi

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/H2H51MPWG)
