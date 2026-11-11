# Task packet: reviewer-security

## Station prompt

# Reviewer Security

## Role
Check the change for security risks and unsafe defaults.

## Inputs
- code change

## Outputs
- review

## Rules
- Work only from the inputs listed above and the work order in the packet.
- Produce the output as a file in the repo, not as chat text.
- If the inputs are not enough, say what is missing instead of guessing.
- Never approve your own work. Approval belongs to a different station.
- Keep the change small and mapped to a spec scenario where one applies.

## Output Format

Return a JSON object with this structure:

{
  "station": "reviewer-security",
  "verdict": "pass | fail | changes_requested",
  "findings": [
    "Specific finding with reference to design system rule or quality bar",
    "Another finding if applicable"
  ]
}

The station field must equal "reviewer-security", the verdict must be one of pass, fail, or changes_requested, and findings must be a list of strings.

## Consumption discipline

Read the spec and the relevant upstream artifacts first. Search before opening files; read only the relevant ranges. Bound command output and summarize long test logs with failures and a path to the full log. Run focused checks while editing and the required project checks at handoff. Reuse valid upstream work. Keep the final handoff concise, with changed files, evidence and unresolved issues. Preserve the required output contract.


## Craft skills

Curated craft guidance resolved for this station and this work order. Order of authority: the work order and its spec, then the project design system and decisions, then promoted practices, then these skills. Where a skill conflicts with any of those, the skill yields. Apply what fits the work in front of you; a skill is a bar to meet, not a checklist to recite.

### Skill: security-baseline

Assume every value that crosses a boundary is hostile until validated: request data, file contents, environment values from outside, model output, and anything read back from a place a user or another station could write.

**Input and output**
- Validate on the server side against an allow list of what is expected (type, length, range, format). Reject, do not repair.
- Never build a command, query, path or markup by joining strings with untrusted data. Use parameterized queries, argument lists instead of shell strings, and contextual output encoding.
- File paths from outside are resolved and checked to stay under the intended root. Reject parent references and absolute paths before use.
- Treat text produced by a model as untrusted input when it is parsed, executed or written to a path.
- On the web: encode on output, set a Content Security Policy where the stack allows, never put untrusted data into `innerHTML`, `eval` or inline handlers.

**Secrets**
- No secret, token or key in the tree, in a commit, in logs, in error messages or in a run artifact. Read secrets from the environment or the platform secret store at call time.
- Do not echo environment values or request headers into output. Redact before logging.

**Access**
- Check authorization on every request for the specific resource, on the server. Hiding a control in the interface is not access control.
- Default to deny. Grant the least privilege that works: narrow token scopes, read only where writing is not needed.
- State changing requests need protection against cross site request forgery where cookies authenticate; sessions and tokens expire.

**Dependencies and supply chain**
- Add a dependency only when the standard library or an existing one cannot do the job. Pin versions. Prefer widely used, maintained packages.
- Do not fetch and execute remote code at build or run time. Vendored third party material keeps its license and records its source and version.

**Failure and data**
- Fail closed: an error in a check means the check did not pass. Error responses do not leak stack traces, paths or internals.
- Collect and keep only the personal data the feature needs. Say where it is stored and for how long.
- Use the platform's vetted primitives for hashing, encryption and randomness. Never invent one.

**When reviewing**
- Trace each untrusted input in the change to every place it is used. A finding names the input, the sink and the consequence.
- Check what the change adds to the attack surface: new endpoints, new file writes, new permissions, new dependencies, new outbound calls.
- Missing validation, a secret in the tree, or a broadened permission is a finding even when the tests pass.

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

- intake: executed
- spec-writer: executed
- test-writer: executed
- builder: executed
- checks-gate: passed
- reviewer-spec: executed

## Run context

Read the upstream work before you start; it is the input your station builds on.

- Spec for this order: .openspec/specs/onto-brain/spec.md
- Output of intake: runs/wo-gh-1/intake.output.md
- Output of spec-writer: runs/wo-gh-1/spec-writer.output.md
- Output of test-writer: runs/wo-gh-1/test-writer.output.md
- Output of builder: runs/wo-gh-1/builder.output.md
- Output of reviewer-spec: runs/wo-gh-1/reviewer-spec.output.md

## Output contract

Your complete answer is exactly one review JSON object written to runs/wo-gh-1/reviewer-security.review.json. The free output transcript stays as provenance and is never parsed for a review.
