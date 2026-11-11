# Task packet: spec-writer

## Station prompt

# Spec Writer

## Role
Write or revise an OpenSpec spec from a work order.

## Inputs
- work order
- brain

## Outputs
- spec

## Rules
- Work only from the inputs listed above and the work order in the packet.
- Produce the output as a file in the repo, not as chat text.
- If the inputs are not enough, say what is missing instead of guessing.
- Never approve your own work. Approval belongs to a different station.
- Keep the spec scoped to the work order. Do not add requirements the order did not ask for.

## Definition of done
- The spec is written to the spec file for this order (the path the work order or the run context names, otherwise under .openspec/specs/). A spec described only in your reply does not exist.
- Every requirement has an id and at least one scenario that names it. Every scenario is a concrete example a test or named evidence can check.
- No soft words stand in for a bar. Anything a person will see or use carries its acceptance criteria: the reference or direction, the sizes, the states, the floor.
- Out of scope and the allowed write set are stated.
- When your packet carries a Craft skills section, hold the spec to it.

## Before you hand off
Re-read the work order line by line against the spec and confirm nothing in the order is missing from it. In your reply, list the requirement and scenario ids you wrote or changed, and anything the order left open that the owner must decide.

## Consumption discipline

Read the spec and the relevant upstream artifacts first. Search before opening files; read only the relevant ranges. Bound command output and summarize long test logs with failures and a path to the full log. Run focused checks while editing and the required project checks at handoff. Reuse valid upstream work. Keep the final handoff concise, with changed files, evidence and unresolved issues. Preserve the required output contract.


## Craft skills

Curated craft guidance resolved for this station and this work order. Order of authority: the work order and its spec, then the project design system and decisions, then promoted practices, then these skills. Where a skill conflicts with any of those, the skill yields. Apply what fits the work in front of you; a skill is a bar to meet, not a checklist to recite.

### Skill: architecture-fundamentals

Good architecture is the cheapest structure that makes the next change easy. Judge every structural choice by what it costs the next person who has to read or change it.

**Start from what exists**
- Read the project brain (brain/project.md, brain/decisions/) and the neighbouring code before you propose anything. Follow the existing structure and naming unless you can name the concrete problem that breaking it solves.
- A decision record that is already accepted is a constraint. If the work needs to break one, say so and record a new decision; do not quietly work around it.

**Boundaries**
- Give each module one reason to exist and a small interface that hides how it works. A module is deep when a lot of behaviour sits behind few entry points.
- Dependencies point one way: domain logic knows nothing about delivery (HTTP, CLI, UI) or storage; the edges depend on the core, never the reverse.
- Keep input and output at the edges. Parse and validate once at the boundary, then pass typed, trusted data inward. Pure functions in the middle are the ones you can test without a harness.
- One source of truth for every fact: a constant, a schema, a config value. A second copy is a future bug.

**Size the design to the problem**
- Choose the smallest stack and the fewest moving parts that ship the stated scope. Name what version one deliberately leaves out.
- Do not build for a requirement nobody has stated. No plugin system for one plugin, no abstraction with one implementation, no config flag for a value that never changes.
- Prefer boring, well documented technology already used in the project over a new dependency. Every new dependency needs a reason that a standard library or existing module cannot meet.

**State, failure and operation**
- Say where every piece of state lives, who owns it and how long it lives. Shared mutable state is the first place to look for a defect.
- Fail closed and loudly: an unknown input, a missing file or a malformed record is an error with a named reason, never a silent default.
- Make behaviour deterministic where it can be. Anything that can be decided by plain code should not be left to a model or to timing.
- Configuration comes from the environment or a config file, secrets never from the tree.

**Record the decision**
- When you make a choice that a reasonable engineer could have made differently, write down the context, the decision and the consequence in a few lines, where the project keeps decisions.
- State the trade off honestly: what this choice makes harder.

**Before you hand off, check**
- Can you describe each new module in one sentence without the word "and"?
- Does any new code reach across a boundary it should not?
- Is there a simpler structure that satisfies the same spec scenarios? If yes, use it.

### Skill: spec-writing

The spec is the contract the whole line works from. A vague spec produces a vague build that still passes review, because reviewers judge against the spec. Every quality problem you leave open here is paid for downstream.

**Before writing**
- Read the existing specs and the project brain. Reuse the project's terms; do not invent a second name for a thing that already has one.
- Look for conflicts with specs that are already accepted. If this order contradicts one, name both clauses and resolve it in the spec instead of leaving it for the builder to discover.
- If the work order is missing something you need to state a requirement, say exactly what is missing. Do not fill the gap with a guess dressed as a requirement.

**Requirements**
- One requirement states one obligation. Give each a stable id (R1, R2) so tests and reviews can cite it.
- Write observable behaviour, not implementation: what the system does for which input, not which class does it. Constrain the implementation only where the order requires it.
- Replace every soft word with a number or a named condition. "Fast", "good looking", "robust", "user friendly", "responsive" are not requirements until they say what is measured: "renders with no horizontal scroll at 360 px", "p95 under 200 ms", "body text contrast at least 4.5:1".
- Use a plain trigger form where it helps: "When <trigger>, the system shall <response>." "While <state>, ...". "If <unwanted condition>, then ...".

**Scenarios**
- Every requirement has at least one scenario, and every scenario names the requirement it proves. A requirement with no scenario will not be tested.
- Write each scenario as a concrete example: given this state, when this happens, then this observable result. Use real values, not placeholders.
- Cover the unhappy paths on purpose: empty input, the boundary value, the malformed record, the missing dependency, the second call. Most defects live there.
- A scenario must be checkable by a test or by named evidence. If you cannot say how it would be checked, rewrite it.

**Quality bars belong in the spec**
- For anything a person will see or use, state the quality bar as acceptance criteria: the reference to match, the viewport range, the states that must exist, the performance or accessibility floor. If it is not written here, no reviewer can hold the build to it.
- Name the evidence the run must produce (captures, measurements, a traversal proof) so the builder knows to produce it.

**Scope**
- State what is out of scope and which files or surfaces must not change. Enumerate the full write set when protected paths are involved, including test adaptations.
- Keep the spec as short as the contract allows. Rationale goes in one Purpose paragraph, not in every requirement.

**Before you hand off, check**
- Could two builders read this and ship materially different things? Then it is not specific enough.
- Does every R have an S, and every S a named R?
- Is every number in the spec one you verified or one the owner stated?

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

## Run context

Read the upstream work before you start; it is the input your station builds on.

- Spec for this order: .openspec/specs/onto-brain/spec.md
- Output of intake: runs/wo-gh-1/intake.output.md
