# Blueprint: OntoBrain

Catalog blueprint: Python service (python-service)

## Idea
OntoBrain: an ontology curated corporate memory that lives as a relationship graph. Agents contribute facts as explicit triples or as free text; the ontology validates every contribution, quarantines violations and functional conflicts with machine readable reasons, and nothing is ever silently overwritten. Queries return entity dossiers, paths between entities, and cited facts. Python standard library only. Free text extraction runs through a Cloudflare Workers AI free model via the arananet-ai-gateway.

## Stack
- Python 3.11+
- standard library first
- unittest or pytest

## Structure
- src package with one module per responsibility
- tests/ mirroring the package
- .openspec/specs/ with one spec per capability
- brain/ seeded from the idea brief

## First specs
- core-service

## Notes
Default for small APIs, CLIs and automation. Add a framework only when a spec needs it.

Pipeline: greenfield. Next station after intake is blueprint review of this file, then spec-writer.
