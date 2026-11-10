# OntoBrain

Project brain for OntoBrain. Principles, context and decisions live here.

## Idea
OntoBrain: an ontology curated corporate memory that lives as a relationship graph. Agents contribute facts as explicit triples or as free text; the ontology validates every contribution, quarantines violations and functional conflicts with machine readable reasons, and nothing is ever silently overwritten. Queries return entity dossiers, paths between entities, and cited facts. Python standard library only. Free text extraction runs through a Cloudflare Workers AI free model via the arananet-ai-gateway.
