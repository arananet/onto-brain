# Task packet: reviewer-design

## Station prompt

# Reviewer Design

## Role
Judge interface output against the project's own design system: its design tokens, component and layout rules, motion rules, and quality bars.

## Inputs
- design system (tokens, rules, quality bars from design/DESIGN.md and design/tokens.json)
- interface output (HTML, React components, CSS, user-facing pages, or other interface artifacts)

## Outputs
- review (JSON format with verdict and findings)

## Rules
- Work only from the inputs listed above and the work order in the packet.
- If the project has no design system (no design/DESIGN.md), your verdict MUST be `changes_requested` with a finding stating that no design system exists for the project.
- If the project has a design system, review the interface output against:
  - Design tokens: Are the correct colors, typography, spacing values being used?
  - Component and layout rules: Do components follow the documented patterns?
  - Motion rules: Does any animation or transition follow the motion guidelines?
  - Quality bars: Does the interface meet the stated quality bars for visual hierarchy, scale contrast, spacing rhythm, and responsive behavior?
- **Authority**: The project's own design system (design/DESIGN.md, design/tokens.json) is the authority for this project. The Design knowledge section in your packet (when present) is reference material that the design system may draw from. On any conflict between the project's design system and the knowledge base, the project's design system wins. A deviation from the knowledge base alone is never a finding; a deviation from the project's design system is.
- Focus on the design system the project has defined. Do not impose external design opinions or preferences that are not documented in the project's design system.
- A design token marked as "TODO" or placeholder means the project hasn't defined that value yet. Flag missing values as findings only if the interface output actually uses undefined tokens.
- Findings should be specific and actionable: cite which quality bar was violated, which token was used incorrectly, or which rule was not followed. When referencing the Design knowledge base in a finding or suggestion, name the specific knowledge entry (e.g., "metrics-blue palette", "data-dense style", "accessibility guideline for contrast").
- Your verdict must be one of: `pass`, `fail`, or `changes_requested`.
- Produce the output as a JSON object, not as chat text.

## Output Format

For visual runs (when Quality Charter is present in your packet), return a JSON object with dual-section structure:

{
  "station": "reviewer-design",
  "verdict": "pass | fail | changes_requested",
  "compliance": {
    "verdict": "pass | fail | changes_requested",
    "findings": [
      "Design system compliance findings (tokens, rules, component patterns)"
    ]
  },
  "quality": {
    "verdict": "pass | fail | changes_requested",
    "findings": [
      "Quality findings comparing output against reference anchors and charter criteria"
    ],
    "anchor": "path/to/anchor/file or 'charter floor only' when no anchors"
  }
}

For non-visual runs (no Quality Charter in packet), return the simple structure:

{
  "station": "reviewer-design",
  "verdict": "pass | fail | changes_requested",
  "findings": [
    "Specific finding with reference to design system rule or quality bar"
  ]
}

### Dual-Section Review (Visual Runs)

For visual runs:

1. **Compliance section**: Judge design system adherence - tokens, component patterns, layout rules, motion guidelines.

2. **Quality section**: Judge visual quality by comparing the output against reference anchors and charter criteria. This is a separate judgment from compliance.
   - When reference anchors are present: Compare the output against the anchors. Name gap categories from the charter criteria (materials, light, scale, contact for physical products; stated criteria for games/illustrations).
   - When no anchors: Judge against charter floor alone.
   - Cite the anchor used in comparison or state "charter floor only" when no anchors available.

The overall verdict is the stricter of the two section verdicts. An output can pass compliance but fail quality, and such a case must be reported as changes_requested or fail at the overall level.

**Same-Subject Identity Consistency (S7)**: When the work order declares an `identity_reference` for runs producing multiple related visual outputs, the quality section may extend beyond individual anchor evaluation to include same-subject identity consistency verification across deliverable outputs. Your packet will specify this requirement when applicable. You must verify that all outputs maintain identical subject identity traits enumerated in the work order (examples for physical products: finish, detail colors, mounting or attachment, proportions and markings; stated equivalents apply for other product types). Divergence in these traits constitutes a quality failure even when each output individually meets anchor criteria. Such failures must name the specific output and trait in your findings, with ruling and evidence recorded in the quality section. This verification is part of quality section judgment, not a separate verdict.

### Quality Criteria by Product Type

When judging quality section findings, name specific criteria gaps:

**Physical products**: materials, light, contact, scale
**Games/Illustrations**: Apply the project's stated standard from the design system

The station field must equal "reviewer-design", and both the overall verdict and section verdicts must be one of pass, fail, or changes_requested.

## Examples

Example 1: No design system exists
- verdict: changes_requested
- finding: "No design system exists for this project. The project must define design/DESIGN.md and design/tokens.json before interface output can be reviewed against design standards."

Example 2: Interface violates quality bar
- verdict: changes_requested
- findings:
  * "Quality bar violation: Scale Contrast - The button text has only 2.8:1 contrast ratio against its background, failing the minimum 4.5:1 requirement stated in the quality bars."
  * "Token usage: The page uses hardcoded color '#FF5733' instead of the defined primary color token."

Example 3: Interface meets design system
- verdict: pass
- findings: (empty list)


<!-- source: design/DESIGN.md -->
## Project design

### Design tokens

```json
{
  "colors": {
    "primary": "TODO",
    "secondary": "TODO",
    "accent": "TODO",
    "background": "TODO",
    "surface": "TODO",
    "text": "TODO",
    "text-secondary": "TODO",
    "error": "TODO",
    "warning": "TODO",
    "success": "TODO",
    "info": "TODO"
  },
  "typography": {
    "font-family-base": "TODO",
    "font-family-heading": "TODO",
    "font-family-mono": "TODO",
    "font-size-base": "TODO",
    "font-size-scale": "TODO",
    "line-height-base": "TODO",
    "line-height-heading": "TODO"
  },
  "spacing": {
    "unit": "TODO",
    "scale": [
      "TODO"
    ]
  },
  "layout": {
    "max-width": "TODO",
    "breakpoint-mobile": "TODO",
    "breakpoint-tablet": "TODO",
    "breakpoint-desktop": "TODO"
  },
  "motion": {
    "duration-fast": "TODO",
    "duration-base": "TODO",
    "duration-slow": "TODO",
    "easing-standard": "TODO",
    "easing-enter": "TODO",
    "easing-exit": "TODO"
  }
}
```

### Quality bars

for Product Pages

These bars apply to every product page or interface this project ships.

### Visual Hierarchy
- [ ] Clear content hierarchy with size, weight, and spacing
- [ ] Important actions are visually prominent
- [ ] Related elements are grouped

### Scale Contrast
- [ ] Minimum 4.5:1 contrast ratio for normal text
- [ ] Minimum 3:1 contrast ratio for large text (18pt+)
- [ ] Interactive elements have sufficient contrast

### Spacing Rhythm
- [ ] Consistent spacing scale used throughout
- [ ] Whitespace creates clear content boundaries
- [ ] Spacing adapts appropriately to different screen sizes

### Responsive Behavior
- [ ] Layout works on mobile, tablet, and desktop
- [ ] Touch targets are at least 44x44px on mobile
- [ ] Text is readable without zooming on any device
- [ ] No horizontal scrolling on standard viewports


## Spec

<!-- source: .openspec/specs/onto-brain/spec.md -->
# OntoBrain

Status: proposed
Slug: onto-brain
Work order: wo-gh-1 (https://github.com/arananet/onto-brain/issues/1)

## Roles
- implementer: builds the change described here
- reviewer: checks the change against this spec
- qa: checks the scenarios below with tests
- product_owner: owns the purpose and accepts the result

## Purpose

OntoBrain is a brain mimic for a corporate corpus: a memory that lives as a relationship graph, curated by an explicit ontology, which agents contribute to and query. Facts enter as structured triples or as free text, the ontology decides what may enter the graph, and every accepted fact keeps the provenance of the contribution that brought it. Nothing is ever silently overwritten: a contribution the ontology forbids, or one that contradicts a functional fact already accepted, is quarantined with a machine readable reason while the graph stays exactly as it was.

Version 1 is deliberately small: Python standard library only (Python 3.11 or newer, per the README badge), one JSON file as the store, a deterministic query layer, and no generative answers.

## Terms

- Triple: subject name, relation, object name, plus subject_type and object_type.
- Fact: an accepted triple, stored as an edge.
- Citation: the memory_id, contributor and timestamp of the memory record that made a fact accepted.
- Timestamp: UTC ISO 8601 with second precision and a Z suffix, for example 2026-11-10T09:30:00Z.
- Error object: a JSON object {"error": "<CODE>", "detail": "<human readable text>"}. CODE is one of the upper case codes named in this spec.

## Requirements

R1. Ontology. The ontology is the JSON file data/ontology.json. It declares entity types and relation types. Version 1 entity types are exactly: Person, Team, Project, Document, Decision, Concept. Each relation type declares the entity types allowed as subject, the entity types allowed as object, and a boolean functional flag; a functional relation allows at most one object per subject. The version 1 relation set is exactly:

| relation | subject types | object types | functional |
|---|---|---|---|
| member_of | Person | Team | false |
| reports_to | Person | Person | true |
| works_on | Person | Project | false |
| owns | Project | Team | true |
| authored | Person | Document | false |
| about | Document | Project, Decision, Concept | false |

On load, the ontology validates itself. If a relation names an entity type that the ontology does not declare, loading raises an error whose message names the relation and the undeclared type, and the program fails closed: no partial ontology is returned and no store file is created or modified. A file that is not valid JSON, or that lacks the entity type list or the relation map, fails closed the same way.

R2. Memory records and graph store. All state lives in one JSON store file with exactly three top level collections:
- memories: every contribution ever received, in arrival order. Each record holds memory_id, contributor, timestamp, kind (triple or text), payload (the contribution as received), outcome, and reason when quarantined. For kind triple the outcome is one of accepted, duplicate, quarantined_violation, quarantined_conflict. Memory ids are assigned in arrival order as M-0001, M-0002 and so on (four digits, zero padded, no gaps, never reused).
- nodes: one per entity, keyed by entity name, holding its type. In version 1 a name identifies one entity across the whole graph, compared exactly (case sensitive).
- edges: one per accepted fact, holding subject, relation, object, and the provenance of the accepting contribution: memory_id, contributor, timestamp.

Every write goes to a sibling temp file in the store's directory and then replaces the store with os.replace, so a reader never sees a half written store and no temp file remains after a successful write. When the store file does not exist, the library treats the state as empty and creates the file on the first write. Memory ids stay unique and gapless while the server handles requests, which v1 guarantees by serialising store operations (one request at a time, or a lock around each load, modify, write cycle).

R3. Contribution. The core library exposes contribution of one explicit triple with a contributor name. subject_type and object_type are required when the entity is new and optional when it already exists (an omitted type then means the stored type). The effective type of an entity is its given type when one is given, else its stored type. Every contribution, whatever its outcome, appends exactly one memory record and returns a result object {"memory_id", "outcome"} plus "reason" when quarantined and "refers_to" (the memory id of the existing accepted fact) for duplicate and quarantined_conflict. Validation runs in this order and stops at the first failure:
1. If the relation is not in the ontology: quarantined_violation, reason UNKNOWN_RELATION. Else if a given type is not a declared entity type, or a new entity has no type: quarantined_violation, reason UNKNOWN_ENTITY_TYPE.
2. If the relation does not allow the effective subject type and object type: quarantined_violation, reason RELATION_NOT_ALLOWED. Else if a given type disagrees with the stored type of an existing entity: quarantined_violation, reason TYPE_MISMATCH.
3. If an accepted edge with the same subject, relation and object exists: outcome duplicate, refers_to that edge's memory id, and the graph does not change.
4. If the relation is functional and an accepted edge already links the subject through that relation to a different object: quarantined_conflict, reason FUNCTIONAL_CONFLICT, refers_to the memory id of the accepted fact.
5. Otherwise: outcome accepted. The edge is added with its provenance and missing nodes are created with their types.

Quarantine and duplicate outcomes never add, change or remove a node or an edge. No step ever overwrites or deletes an existing edge.

R4. HTTP API. A server built on the standard library http.server exposes the library as JSON endpoints. Every response body is JSON with Content-Type application/json.

| method and path | input | success answer |
|---|---|---|
| POST /contribute/triple | JSON body: contributor, subject, relation, object, subject_type, object_type (types optional per R3) | 200, the R3 result object |
| POST /contribute/text | JSON body: contributor, text | 200, the R5 text result object |
| GET /entity/{name} | name URL encoded in the path (Ana%20Ruiz) | 200, the R6 dossier |
| GET /path?from=A&to=B | query parameters | 200, the R6 path answer |
| GET /ask?entity=A&relation=R | query parameters | 200, the R6 ask answer |
| GET /quarantine | none | 200, {"quarantined": [memory records with outcome quarantined_violation or quarantined_conflict, ascending memory id]} |

A quarantined or duplicate contribution is still a 200: the outcome is in the body. Error answers are error objects with these statuses: a body that is not valid JSON or not a JSON object is 400 MALFORMED_BODY; a missing or non string required field is 400 MISSING_FIELD with the field named in detail; a missing query parameter is 400 MISSING_PARAMETER; an unknown entity in a query is 404 ENTITY_NOT_FOUND; an unknown path or method is 404 NOT_FOUND. No answer ever contains a Python traceback. A malformed request appends no memory record. The server takes its store path from --store or ONTOBRAIN_STORE and its port from --port or ONTOBRAIN_PORT; the default port is 8765 (as the README states). When the store file does not exist at startup, the server loads data/seed.json through R7 before serving.

R5. Free text extraction. The library defines an extractor interface: a callable that takes text and returns an extraction result holding the model id, the raw model output, the candidate triples, and an extraction error code or null. Two implementations ship:
- A deterministic fake extractor in the test suite (under tests/) returns canned candidates and canned raw output, so the offline tests never touch a network.
- WorkersAIExtractor in the library calls a Cloudflare Workers AI model through the arananet-ai-gateway workers-ai route: POST {base}/workers-ai/v1/chat/completions with an OpenAI style chat completions body. base is ONTOBRAIN_GATEWAY_BASE when set (the gateway root, https://gateway.ai.cloudflare.com/v1/{account}/{gateway}); otherwise it is derived from ANTHROPIC_BASE_URL by replacing its trailing /anthropic segment, the same convention tools/codex_station.py uses for its OpenAI route. The token comes from CF_AIG_TOKEN and is sent as the header cf-aig-authorization: Bearer <token>. The model is @cf/meta/llama-3.1-8b-instruct unless ONTOBRAIN_EXTRACTOR_MODEL is set. The prompt names every entity type and every relation with its allowed types from the loaded ontology, and asks for only a JSON list of objects with the keys subject, relation, object, subject_type, object_type. The call has a 30 second timeout.

Extraction is defensive and never invents a triple. It parses the model's message content after trimming whitespace and at most one surrounding markdown code fence. Each failure yields zero candidates and one of these error codes: GATEWAY_NOT_CONFIGURED (no base can be resolved), TOKEN_MISSING (CF_AIG_TOKEN unset or empty, in which case no request is sent), CALL_FAILED (network error or timeout), HTTP_ERROR (any status other than 200, with the status recorded), NON_JSON_OUTPUT (the content is not a JSON list). A list element that is not an object with the five string keys is dropped, and the number dropped is recorded. Nothing raises out of the extractor.

POST /contribute/text (and its library function) appends one memory record of kind text whose payload holds the text and which also holds model, raw_output, extraction_error and the list of memory ids of its candidates. Its outcome is extracted when extraction_error is null and extraction_failed otherwise. Then each candidate goes through R3 exactly as a triple from the same contributor, each getting its own triple memory record carrying source_memory_id set to the text record's id. The text result object is {"memory_id", "model", "raw_output", "extraction_error", "candidates": [{"triple", "memory_id", "outcome", "reason"?, "refers_to"?}]}.

R6. Query. All queries are deterministic and return citations, never generated prose. Facts in every answer are ordered by ascending memory id, and each fact is {"subject", "relation", "object", "memory_id", "contributor", "timestamp"}.
- dossier(name): {"entity": {"name", "type"}, "facts": [every accepted edge where the entity is subject or object]}.
- path(from, to): breadth first search over accepted edges, traversable in either direction. Neighbours are expanded in ascending memory id of the connecting edge, so the same store always returns the same path. Found: {"found": true, "entities": [from, ..., to], "edges": [the facts used, in chain order]}. When from equals to: found true, entities [from], edges []. No path: {"found": false, "result": "NO_PATH"} with status 200, not an error.
- ask(entity, relation): {"entity", "relation", "facts": [accepted edges with that subject and that relation]}. An empty list is a valid answer.
- An entity name that is not a node in any query (dossier, either end of path, ask) returns the error ENTITY_NOT_FOUND naming the entity.

R7. Seed corpus. data/seed.json holds a fictional company of 8 to 12 entities and 10 to 14 facts, each fact a triple with both types, all valid under R1 and none conflicting with another. It uses every relation of R1 at least once, contains at least one reports_to fact, and forms at least two connected components, so a no path query between seeded entities exists. It does not use the S5 entity names (Lena Ortiz, Data Platform, Project Kestrel). Loading the seed contributes its facts in file order through R3 with contributor "seed": on an empty store every seed fact is accepted with memory ids M-0001 through M-00NN in file order. Loading it a second time adds no node and no edge; each repeat is recorded with outcome duplicate.

R8. Layout and entry points. Source lives in the package src/onto_brain/ with one module per responsibility: ontology.py, store.py, curation.py, extraction.py, queries.py, server.py, plus seed.py for R7 and __init__.py. Tests mirror the package under tests/ (test_ontology.py, test_store.py, test_curation.py, test_extraction.py, test_queries.py, test_server.py, test_seed.py, and a layout test), import the real modules from src/onto_brain, and put src on sys.path themselves. These files, with the helpers fake_extractor.py, stub_gateway.py, ob_helpers.py, the S5 check live_s5_check.py and the supplementary test_spec_supplement.py, already exist at the base ref of this run (commit 4ebe606, the HEAD the line started from) and are protected: the source must pass them as they stand. Any additional test is a new file whose name does not exist at the base ref, imports the real modules from src/onto_brain, and is discovered by the same command. The offline suite runs from the repository root with python3 -m unittest discover -s tests -v and no environment variables. The server starts with PYTHONPATH=src python3 -m onto_brain.server, and the README quickstart shows that exact command. No import beyond the Python standard library anywhere, including the tests.

## Scenarios

Each scenario lists the requirements it proves. S1 to S4, S6, S7 and S8 run in the offline suite. S5 is a separate live check.

S1: ontology loads and self validation fails closed. Proves R1.
- a. Loading data/ontology.json returns exactly the six entity types and the six relations of the R1 table, with the listed subject types, object types and functional flags.
- b. Given a copy in a temp directory where reports_to has object type Manager, loading raises an error whose message contains reports_to and Manager, and a store path in the same temp directory still does not exist afterwards.
- c. Given a copy that is not valid JSON, loading raises an error and no store is created.

S2: structured contribution accepted with provenance. Proves R2, R3 step 5, R4, R6 dossier.
- a. Given a temp store seeded from data/seed.json with N seed facts, when the library contributes (contributor agent-1, Lena Ortiz, Person, member_of, Data Platform, Team), then the result is outcome accepted with memory_id M-00(N+1), the store file has exactly the keys memories, nodes, edges, nodes holds Lena Ortiz as Person and Data Platform as Team, the new edge carries that memory id, contributor agent-1 and a timestamp matching ^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$, and no temp file remains in the store directory.
- b. When the same kind of contribution (agent-2, Lena Ortiz, works_on, Project Kestrel, Project) is POSTed to /contribute/triple on a server started on an ephemeral port against that store, the answer is 200 with outcome accepted and memory_id M-00(N+2), and GET /entity/Lena%20Ortiz returns both facts in memory id order with their citations.
- c. Memory ids across a. and b. are consecutive with no gap.

S3: ontology violations quarantined, duplicates recorded, graph unchanged. Proves R3 steps 1 to 3, R4 errors.
- For each case below, given the seeded store with node count n and edge count e, the answer has the stated outcome and reason, a memory record with that outcome and reason exists, and the node and edge counts are still exactly n and e:
- a. (Lena Ortiz, Person, owns, Data Platform, Team): quarantined_violation, RELATION_NOT_ALLOWED.
- b. (Lena Ortiz, Robot, member_of, Data Platform, Team): quarantined_violation, UNKNOWN_ENTITY_TYPE.
- c. (Lena Ortiz, Person, mentors, Data Platform, Team): quarantined_violation, UNKNOWN_RELATION.
- d. (Omar Diaz, no subject_type, member_of, a seeded Team, Team), where Omar Diaz is not a node: quarantined_violation, UNKNOWN_ENTITY_TYPE.
- e. (a seeded Person, Person, works_on, a seeded Document D, Project): the effective pair Person to Project is allowed, but D is stored as Document, so quarantined_violation, TYPE_MISMATCH.
- f. an exact repeat of a seeded fact: outcome duplicate, refers_to its seed memory id.
- g. GET /quarantine lists the records of a to e with their reasons, ascending memory id, and none of f.
- h. POST /contribute/triple with body {not json returns 400 MALFORMED_BODY; a body without contributor returns 400 MISSING_FIELD; GET /path without to returns 400 MISSING_PARAMETER; GET /nope returns 404 NOT_FOUND. No answer contains the text Traceback, and the memory count is unchanged by these four requests.

S4: functional conflict quarantined, accepted fact kept. Proves R3 step 4.
- Given a seeded fact (P, reports_to, M1) accepted as memory id X, when agent-1 contributes (P, reports_to, M2) with M2 another seeded Person, the answer is quarantined_conflict, reason FUNCTIONAL_CONFLICT, refers_to X; ask(P, reports_to) still returns exactly one fact, the one to M1 cited with X; and the edge count is unchanged. The same holds for owns with a second Team.

S5: free text contribution through the live extractor. Proves R5 live path. Run as python3 tests/live_s5_check.py (not discovered by the offline suite because its name does not start with test_), with ONTOBRAIN_EXTRACTOR_MODEL unset.
- a. Preflight: POST {base}/workers-ai/v1/chat/completions with the CF_AIG_TOKEN token and body {"model": "@cf/meta/llama-3.1-8b-instruct", "messages": [{"role": "user", "content": "Reply with the word ok."}], "max_tokens": 8}. Record the HTTP status and the pinned model id.
- b. If the preflight answers 200: start the R4 server on an ephemeral 127.0.0.1 port against a fresh temp store (seeded at startup per R4) using WorkersAIExtractor, POST /contribute/text with contributor live-s5 and the text "Lena Ortiz is a member of the Data Platform team and works on Project Kestrel." (expected triples: Lena Ortiz member_of Data Platform; Lena Ortiz works_on Project Kestrel), then POST /contribute/text with "Project Kestrel reports to Lena Ortiz." (expected: a reports_to with a Project subject, which R3 quarantines as RELATION_NOT_ALLOWED when typed Project, or as TYPE_MISMATCH when typed Person while Project Kestrel is stored as Project). Record the model id from the answer (it must equal @cf/meta/llama-3.1-8b-instruct), the raw extraction, the expected triples next to the extracted triples, and the outcome and reason of each extracted triple. S5 is RUN. Whether the model extracted the expected triples is reported as observed, not adjusted.
- c. If the preflight does not answer 200, or CF_AIG_TOKEN or the base is absent: the check prints NOT RUN with the status (or the missing variable name) and the first 300 characters of the response body, and S5 is reported NOT RUN.
- d. In every case the token value appears in no output, file or record. Substituting another model, retrying with another model, or reporting S5 as passed without the live call fails this spec.

S6: dossier, path and ask return cited facts; seed is idempotent. Proves R6, R7.
- a. data/seed.json meets every R7 count and coverage rule; loading it into an empty store accepts every fact with memory ids M-0001 onward in file order and contributor seed.
- b. Loading it a second time leaves node and edge counts unchanged and appends one duplicate record per seed fact.
- c. The dossier of a seeded person lists every seeded fact touching that person, each with its seed memory id and contributor seed, in memory id order.
- d. path between two seeded entities connected through at least two edges returns found true, the expected entity chain and the cited edges; the same call twice returns identical answers; path from an entity to itself returns entities [it] and edges [].
- e. path between entities in different seed components returns {"found": false, "result": "NO_PATH"} with status 200 over HTTP.
- f. ask(a seeded person, member_of) returns only member_of facts, each cited; ask(a seeded Team, works_on) returns an empty list.
- g. dossier, path and ask for "Nobody Here" each return ENTITY_NOT_FOUND (404 over HTTP).

S7: offline extraction is defensive and uses the R3 path. Proves R5 offline. Uses the fake extractor and, for WorkersAIExtractor, a local stub HTTP server on 127.0.0.1 reached through ONTOBRAIN_GATEWAY_BASE, so no external network is touched.
- a. With the fake extractor returning two valid candidates and one RELATION_NOT_ALLOWED candidate, contributing a text records one text memory with outcome extracted, model, raw_output and three candidate memory ids; the three triple records carry source_memory_id equal to the text record id; two are accepted and one is quarantined_violation with RELATION_NOT_ALLOWED.
- b. WorkersAIExtractor against the stub: the request goes to /workers-ai/v1/chat/completions, carries cf-aig-authorization: Bearer <test token>, names model @cf/meta/llama-3.1-8b-instruct, and a prompt that contains every R1 entity type and relation name. With ONTOBRAIN_EXTRACTOR_MODEL=@cf/test/model the request names that model instead.
- c. Stub answers that each yield zero candidates and the stated error, with no exception: status 500 gives HTTP_ERROR; content "I think Lena is in Data Platform" gives NON_JSON_OUTPUT; content {"subject": "x"} (an object, not a list) gives NON_JSON_OUTPUT; the stub closing the connection gives CALL_FAILED. CF_AIG_TOKEN unset gives TOKEN_MISSING and the stub receives no request. Neither base variable set gives GATEWAY_NOT_CONFIGURED. Each failing text contribution records a text memory with outcome extraction_failed and leaves node and edge counts unchanged.
- d. Content wrapped in a ```json fence holding a valid list yields its candidates; a list holding one valid object and one object missing object_type yields one candidate and a dropped count of 1.

S8: layout, standard library only, no dashes, no secret. Proves R8 and the guardrails.
- a. Every module named in R8 exists under src/onto_brain/, and data/ontology.json and data/seed.json exist.
- b. Every import in src/ and tests/ resolves to the standard library (checked against sys.stdlib_module_names), to onto_brain, or to a helper module that is itself a file under tests/.
- c. No file in src/, tests/, data/ or the README contains U+2014 or U+2013.
- d. python3 -m onto_brain.server --help, run with PYTHONPATH=src, exits 0 and its output names the default port 8765.
- e. In the S7 tests, after each text contribution made through WorkersAIExtractor with the test token set, the raw text of the store file does not contain the test token string, and neither does the text result object.

## Guardrails

Standard library only: no database, no web framework, no third party package in source or tests. No MCP server in version 1; MCP is a named follow on, not part of this build. No generative query answers. Tests run offline against the fake extractor and a local stub; they pass with no network and no CF_AIG_TOKEN. The only external network call is the S5 live check, which reads its token from the environment and is reported separately from the offline suite result. The CF_AIG_TOKEN value is never printed, logged, stored, returned in an answer or committed. No em dash or en dash characters in any produced file.

## Builder report contract

runs/wo-gh-1/builder.output.md carries:
- a scenario table with one line per scenario S1, S2, S3, S4, S5, S6, S7, S8, each marked RUN or NOT RUN;
- the offline suite summary line copied verbatim from python3 -m unittest discover -s tests -v (the line beginning with Ran that states the test count, followed by the OK or FAILED line);
- for S5: the probe HTTP status, the pinned model id @cf/meta/llama-3.1-8b-instruct, and either the raw extraction with the per triple outcomes, or the words NOT RUN with the probe body excerpt.

## Out of scope

- MCP server, authentication of API callers, multi process or concurrent writers, a database, a web UI.
- Generated prose answers, embeddings, fuzzy or case insensitive entity matching, entity merging or aliases.
- Editing, retracting or releasing quarantined memories; any write path other than R3 and R5.
- Ontology changes at runtime; relations or types beyond the R1 table.
- Merging, deploying or publishing anything. The run stops at the human gate.

## Allowed write set

- src/onto_brain/__init__.py, ontology.py, store.py, curation.py, extraction.py, queries.py, server.py, seed.py
- data/ontology.json, data/seed.json
- new files under tests/ only (for example additional test_*.py files or an optional tests/__init__.py), with names that do not exist at the base ref.
- Protected, must not be created over, modified or deleted: every file under tests/ that exists at the base ref (commit 4ebe606): fake_extractor.py, live_s5_check.py, ob_helpers.py, stub_gateway.py, test_curation.py, test_extraction.py, test_layout.py, test_ontology.py, test_queries.py, test_seed.py, test_server.py, test_spec_supplement.py, test_store.py (13 files). If one of them contradicts this spec, the builder reports the clause and the test instead of editing the test.
- README.md: only the Quickstart and test commands, to match R4 and R8.
- runs/wo-gh-1/ station outputs, including builder.output.md.

Must not change: .github/, tools/, anvil.json, anvil.yaml, .openspec/config.yaml, brain/, design/, status/, work-orders/, work_orders/, BLUEPRINT.md, OPERATOR-NOTES.md, LICENSE and the other repository policy files.


## Diff summary

- .openspec/specs/onto-brain/spec.md: +2, -2
- runs/wo-gh-1/builder.output.md: +46, -37
- runs/wo-gh-1/builder.output.md.usage.json: +13, -13
- runs/wo-gh-1/builder.transcript.md: +12, -10
- runs/wo-gh-1/checks-gate.pre-review.output.md: +4, -3
- runs/wo-gh-1/envelopes/builder.envelope.json: +11, -11
- runs/wo-gh-1/envelopes/checks-gate.envelope.json: +3, -2
- runs/wo-gh-1/envelopes/intake.envelope.json: +1, -1
- runs/wo-gh-1/envelopes/reviewer-architecture.envelope.json: +18, -18
- runs/wo-gh-1/envelopes/reviewer-security.envelope.json: +16, -17
- runs/wo-gh-1/envelopes/reviewer-spec.envelope.json: +16, -16
- runs/wo-gh-1/envelopes/reviewer-tests.envelope.json: +18, -17
- runs/wo-gh-1/envelopes/spec-writer.envelope.json: +11, -11
- runs/wo-gh-1/envelopes/test-writer.envelope.json: +11, -11
- runs/wo-gh-1/intake.output.md.usage.json: +12, -12
- runs/wo-gh-1/reviewer-architecture.output.md: +7, -7
- runs/wo-gh-1/reviewer-architecture.output.md.usage.json: +12, -12
- runs/wo-gh-1/reviewer-architecture.review.json: +7, -7
- runs/wo-gh-1/reviewer-security.output.md: +6, -10
- runs/wo-gh-1/reviewer-security.output.md.usage.json: +12, -12
- runs/wo-gh-1/reviewer-security.review.json: +5, -6
- runs/wo-gh-1/reviewer-spec.output.md: +6, -6
- runs/wo-gh-1/reviewer-spec.output.md.usage.json: +12, -12
- runs/wo-gh-1/reviewer-spec.review.json: +5, -5
- runs/wo-gh-1/reviewer-tests.output.md: +10, -6
- runs/wo-gh-1/reviewer-tests.output.md.usage.json: +12, -12
- runs/wo-gh-1/reviewer-tests.review.json: +7, -6
- runs/wo-gh-1/routing.json: +3, -3
- runs/wo-gh-1/spec-writer.output.md: +6, -6
- runs/wo-gh-1/spec-writer.output.md.usage.json: +13, -13
- runs/wo-gh-1/spec-writer.transcript.md: +16, -19
- runs/wo-gh-1/test-writer.output.md: +40, -29
- runs/wo-gh-1/test-writer.output.md.usage.json: +13, -13
- runs/wo-gh-1/test-writer.transcript.md: +16, -23
- src/onto_brain/extraction.py: +4, -0

## File access allowlist

This packet may only embed content from:
- design/DESIGN.md
- design/tokens.json
- .openspec/specs/onto-brain/spec.md
- .openspec/specs/onto-brain/spec.md
- runs/wo-gh-1/builder.output.md
- runs/wo-gh-1/builder.output.md.usage.json
- runs/wo-gh-1/builder.transcript.md
- runs/wo-gh-1/checks-gate.pre-review.output.md
- runs/wo-gh-1/envelopes/builder.envelope.json
- runs/wo-gh-1/envelopes/checks-gate.envelope.json
- runs/wo-gh-1/envelopes/intake.envelope.json
- runs/wo-gh-1/envelopes/reviewer-architecture.envelope.json
- runs/wo-gh-1/envelopes/reviewer-security.envelope.json
- runs/wo-gh-1/envelopes/reviewer-spec.envelope.json
- runs/wo-gh-1/envelopes/reviewer-tests.envelope.json
- runs/wo-gh-1/envelopes/spec-writer.envelope.json
- runs/wo-gh-1/envelopes/test-writer.envelope.json
- runs/wo-gh-1/intake.output.md.usage.json
- runs/wo-gh-1/reviewer-architecture.output.md
- runs/wo-gh-1/reviewer-architecture.output.md.usage.json
- runs/wo-gh-1/reviewer-architecture.review.json
- runs/wo-gh-1/reviewer-security.output.md
- runs/wo-gh-1/reviewer-security.output.md.usage.json
- runs/wo-gh-1/reviewer-security.review.json
- runs/wo-gh-1/reviewer-spec.output.md
- runs/wo-gh-1/reviewer-spec.output.md.usage.json
- runs/wo-gh-1/reviewer-spec.review.json
- runs/wo-gh-1/reviewer-tests.output.md
- runs/wo-gh-1/reviewer-tests.output.md.usage.json
- runs/wo-gh-1/reviewer-tests.review.json
- runs/wo-gh-1/routing.json
- runs/wo-gh-1/spec-writer.output.md
- runs/wo-gh-1/spec-writer.output.md.usage.json
- runs/wo-gh-1/spec-writer.transcript.md
- runs/wo-gh-1/test-writer.output.md
- runs/wo-gh-1/test-writer.output.md.usage.json
- runs/wo-gh-1/test-writer.transcript.md
- src/onto_brain/extraction.py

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

## Rendered evidence

**Note:** Rendered evidence could not be captured for this run. Reason: no servable configuration found. This review judged source only.


## Design knowledge

**Authority**: The project's own design system (design/DESIGN.md, design/tokens.json) is the authority for this project. The knowledge base below is reference material that the design system may draw from. On any conflict, the project's design system wins. A deviation from the knowledge base alone is not a finding; a deviation from the project's design system is.

**Note**: No product type slice matched. General guidelines only.

### Product Type: Undeclared

No specific product type declared. Using general guidelines only.

### UX Guidelines

**Accessibility:**
- Maintain minimum 4.5:1 contrast ratio for normal text, 3:1 for large text (18pt+)
- Touch targets must be at least 44x44px on mobile devices

**Feedback:**
- Loading states should appear after 300ms delay to avoid flashing
- Provide immediate visual feedback for user actions

**Forms:**
- Form fields should have clear labels and validation feedback
- Error messages should explain what went wrong and how to fix it

**Hierarchy:**
- Establish clear visual hierarchy using size, weight, and color
- Important actions should be visually prominent and easy to locate

**Motion:**
- Keep animation durations between 200-400ms for most transitions
- Provide reduced motion alternatives for users with vestibular sensitivity

**Responsive:**
- Test layouts at mobile (320-768px), tablet (768-1024px), and desktop (1024px+) breakpoints
- Avoid horizontal scrolling on standard viewports

**Spacing:**
- Use consistent spacing scale throughout (e.g., 4px, 8px, 16px, 24px, 32px)
- Group related elements together with whitespace separating distinct sections


## Quality Charter

Product type: physical_product

Observable criteria:

- **Materials**: Surfaces read as the materials the product is actually made of
- **Light**: One coherent light story, with shadows and reflections that agree with it
- **Contact**: Objects meet skin, surfaces and each other the way physical things do
- **Scale**: The object's size reads true against its context and human anatomy


## Reference Anchors

⚠️ **WARNING**: This run has no reference anchors.

The review will proceed under the charter floor alone.

