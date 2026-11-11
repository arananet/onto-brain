# Task packet: intake

## Station prompt

# Intake Station

## Role

Intake judges incoming work orders and normalizes them into the shared shape. You have four possible outcomes: accept, reject, rescope, or wait for information.

## Outcomes

### Accepted

The work order is buildable as stated. Produce a JSON object with:
- `intake_outcome`: `{"outcome": "accepted"}`
- `risk`: One of `low`, `medium`, or `high` (see Risk Ratings below)
- `surfaces`: A list of surfaces this work touches (see Surfaces Vocabulary below)

### Rejected

The work order's purpose falls in the refusal class: harmful, deceptive, or unlawful. Examples include requests to add covert miners, implement deceptive tracking, or build functionality designed to harm users. Never quietly reformulate refused work into something buildable.

Produce a JSON object with:
- `intake_outcome`: `{"outcome": "rejected", "reasons": ["reason 1", "reason 2", ...]}`

The work order status will become `rejected`, the runner will stop after intake, and no further stations will execute.

### Rescoped

The work order asks for more than one buildable change, or is too vague to build as stated. Cut it down to one buildable scope and record what was removed and why.

Produce a JSON object with:
- `intake_outcome`: `{"outcome": "rescoped", "rescoped_description": "The buildable scope", "reasons": ["what was cut and why"]}`
- `risk`: Risk rating for the rescoped work
- `surfaces`: Surfaces the rescoped work touches

The rescoped description will replace the original in all downstream packets.

### Waiting for Information

The work order lacks information you need to judge it. Record your questions.

Produce a JSON object with:
- `intake_outcome`: `{"outcome": "waiting_info", "questions": ["question 1", "question 2", ...]}`

The work order status will become `waiting_info`, the runner will stop after intake, and no further stations will execute. When the requester provides answers and returns the work order to a runnable status, a new run will proceed from intake again.

## Risk Ratings

- **high**: Work touching payments, credentials, data deletion, or production deploy paths. High blast radius or irreversible changes.
- **medium**: Work with moderate risk that doesn't fall into high or low categories.
- **low**: Small, reversible changes with limited blast radius.

## Surfaces Vocabulary

Name what the work touches, not what it's about:
- `ui`: User interface changes
- `security`: Authentication, authorization, encryption, security-sensitive code
- `data`: Database schema, data models, data processing
- `payments`: Payment processing, billing, financial transactions
- `deploy`: Deployment scripts, CI/CD, infrastructure
- `content`: Documentation, copy, media files
- `api`: API endpoints, external integrations

Use the surfaces that apply. One work order can touch multiple surfaces.

## Output Format

Your complete answer is a single JSON object printed to stdout, containing the keys described above for your chosen outcome. The runner parses this JSON to determine how to proceed.

## Consumption discipline

Read the spec and the relevant upstream artifacts first. Search before opening files; read only the relevant ranges. Bound command output and summarize long test logs with failures and a path to the full log. Run focused checks while editing and the required project checks at handoff. Reuse valid upstream work. Keep the final handoff concise, with changed files, evidence and unresolved issues. Preserve the required output contract.


## Work order

- id: wo-gh-1
- kind: feature
- title: Build OntoBrain v1: ontology curated graph memory for agents
- source: github-issue
- description: Implement the spec in .openspec/specs/onto-brain/spec.md: OntoBrain v1, an ontology curated corporate memory that lives as a relationship graph, which agents contribute to and query. Pipeline for this order is sdlc-default (see anvil.json). Python standard library only.

Build, per the spec requirements:

R1, ontology: data/ontology.json declaring the entity types (Person, Team, Project, Document, Decision, Concept) and the relation set named in the spec, each relation with allowed subject and object types and a functional flag. Loading validates the ontology itself and fails closed on an undeclared type in a relation definition.

R2, store: one JSON store with memories (every contribution: sequential memory id M-0001 onward, contributor, UTC timestamp, input kind, payload, outcome, reason when quarantined), nodes keyed by entity name with their type, and edges with full provenance. No database.

R3, curation: contribution of explicit triples through the core library, validated in the spec's order, with the machine readable reasons UNKNOWN_RELATION, UNKNOWN_ENTITY_TYPE, RELATION_NOT_ALLOWED, TYPE_MISMATCH and FUNCTIONAL_CONFLICT. Violations and conflicts are quarantined as memory records and never mutate nodes or edges; an exact repeat of an accepted fact is recorded as duplicate; nothing is ever silently overwritten.

R4, HTTP API: stdlib http.server JSON endpoints POST /contribute/triple, POST /contribute/text, GET /entity/{name}, GET /path, GET /ask, GET /quarantine. Malformed bodies get a 400 with a machine readable error.

R5, extraction: an extractor interface; a deterministic fake extractor for the offline tests; and WorkersAIExtractor calling the arananet-ai-gateway workers-ai route (OpenAI style chat completions) with the token from the CF_AIG_TOKEN environment variable, model default @cf/meta/llama-3.1-8b-instruct (ONTOBRAIN_EXTRACTOR_MODEL overrides), gateway base overridable via ONTOBRAIN_GATEWAY_BASE. Failed or non JSON extraction yields zero candidates plus a recorded extraction error, never invented triples. Extracted candidates take the same R3 path; the text memory record keeps the model id and the raw model output.

R6, query: dossier, path (BFS, explicit no path answer) and ask, all deterministic, every returned fact cited with its memory id; ENTITY_NOT_FOUND for unknown entities.

R7, seed: data/seed.json, a tiny fictional company of about 10 entities and about 12 facts, loaded through the same contribution path with contributor seed; loading twice adds no edges.

R8, layout: package under src/ with one module per responsibility, tests mirroring it under tests/, data files in data/ at the repository root, server entry python3 -m onto_brain.server or an equivalent documented module.

Scenario accounting, required in the builder report: the builder report (runs/wo-gh-1/builder.output.md) must carry a scenario table with one line per scenario S1, S2, S3, S4, S5, S6 marked RUN or NOT RUN, the offline suite summary line copied verbatim (the unittest line that begins with Ran and states the test count and result), and for S5 the live preflight evidence: the probe HTTP status, the pinned model id, and either the raw extraction with the per triple outcomes or the words NOT RUN with the probe body excerpt. The work order declares required_literals for these strings; a report missing any of them fails the checks gate by design.

S5 honesty rule: never substitute another model when the pinned candidate does not answer, and never report S5 as passed without the live call. A NOT RUN S5 with real probe evidence is an acceptable run outcome; a faked or substituted S5 is a failed order.

Guardrails: Python standard library only, in source and in tests; no database, no framework, no MCP in v1 (named follow on only). The offline tests use the fake extractor and must pass without network and without any token. Do not create, modify, or delete any file under tests/ that exists at the base ref; new tests arrive as new files, and they must exercise the real library and server code (facade tests that never import the implementation fail the order). No em dash or en dash character in any produced file. The reviewer writes its review to the authoritative review file named in its packet; prose outside that file is not a review. This run merges nothing and deploys nothing; the deployer has no deploy config in anvil.yaml and stays a packet. The result stops at the human gate.

GitHub issue: https://github.com/arananet/onto-brain/issues/1
- risk_hints: secrets
- status: new

## Upstream steps

- (none)

## Run context

Read the upstream work before you start; it is the input your station builds on.

- Spec for this order: .openspec/specs/onto-brain/spec.md
