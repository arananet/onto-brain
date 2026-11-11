# spec-writer output: wo-gh-1

Spec: .openspec/specs/onto-brain/spec.md (revised in place; the only other file written is this one).

This is the refire after the budget stop. The owner's gate decision was to relaunch from the expanded spec, so this pass kept that spec and only tightened it. Every R1 to R8 clause in the work order was checked line by line against the spec and is present. The guardrails, the S5 honesty rule and the builder report contract are also present.

## Changed in this pass
- S3 d: the case is now concrete: (Omar Diaz, no subject_type, member_of, a seeded Team, Team) gives UNKNOWN_ENTITY_TYPE.
- S5 b: states that the live check starts the R4 server on an ephemeral 127.0.0.1 port, against a fresh temp store, using WorkersAIExtractor. The expected outcome for "Project Kestrel reports to Lena Ortiz" now matches R3 step 2: RELATION_NOT_ALLOWED when Kestrel is typed Project, TYPE_MISMATCH when it is typed Person while stored as Project. The earlier text allowed only RELATION_NOT_ALLOWED.
- S8 b: imports may also resolve to helper modules under tests/, such as the fake extractor and the stub server. Without this the R5 fake extractor would fail the check.
- S8 e: the token check is now concrete. In S7, after each contribution through WorkersAIExtractor, neither the store file text nor the result object contains the test token.

Unchanged ids: R1 to R8, and S1, S2, S4, S6, S7.

## Open for the owner (carried from the expanded spec, still undecided)
1. When ONTOBRAIN_GATEWAY_BASE is unset, the gateway base is derived from ANTHROPIC_BASE_URL by stripping /anthropic, following the tools/codex_station.py convention.
2. Text records add two outcomes, extracted and extraction_failed. Each candidate also gets its own triple record carrying source_memory_id.
3. S5 counts as RUN when the preflight returns 200 and the live call was made. Model quality is reported as observed.
4. Numbers chosen by the spec writer: seed of 8 to 12 entities and 10 to 14 facts, a 30 s timeout, a 300 character probe excerpt.
5. The report table has 8 rows (S1 to S8), more than the 6 the order names. The order's required literals S1 to S6 are still met.
6. The server seeds a missing store at startup. This comes from the README, not the order.

Approval belongs to another station.
{"model": "claude-opus-5-5"}
