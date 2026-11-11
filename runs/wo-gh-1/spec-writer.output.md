# spec-writer output: wo-gh-1

Spec: .openspec/specs/onto-brain/spec.md (revised in place). This file is the only other file written.

I checked the work order line by line against the spec. Every part of the order is in the spec: R1 to R8, the scenario accounting (S1 to S6 rows, the verbatim "Ran" line, the S5 probe status, pinned model id and raw extraction or NOT RUN with the probe body excerpt), the S5 honesty rule, and the guardrails (stdlib only in source and tests, no database, no framework, no MCP, offline tests without network or token, protected tests/, new tests must exercise the real code, no em or en dash, review file, no merge or deploy, human gate).

## Changed in this pass
- R8: the base ref was given as commit 0a55e11. That commit does not exist in this repository. The run's base ref is 4ebe606 (HEAD when the line started). R8 now names 4ebe606.
- R8 and Allowed write set: tests/test_spec_supplement.py is tracked at the base ref, but the protected list left it out. A builder could have edited it without breaking the spec's wording. Under the order ("Do not create, modify, or delete any file under tests/ that exists at the base ref") it is protected. The list now has 13 files, test_spec_supplement.py included.

Unchanged ids: R1 to R7, and S1 to S8. No requirement or scenario was added, removed or reworded.

Evidence: at the base ref, `python3 -m unittest discover -s tests` with an empty environment gives "Ran 83 tests ... OK". The spec has no U+2013 or U+2014 character.

## Open for the owner (carried over, still undecided)
1. When ONTOBRAIN_GATEWAY_BASE is unset, the spec derives the base from ANTHROPIC_BASE_URL (the tools/codex_station.py convention). The order names only the override.
2. Text records add the outcomes extracted and extraction_failed. Each candidate gets its own triple record with source_memory_id.
3. S5 counts as RUN when the preflight returns 200 and the live call was made. Model quality is reported as observed.
4. These numbers were chosen by the spec writer: a seed of 8 to 12 entities and 10 to 14 facts (the order says "about 10" and "about 12"), a 30 s timeout, and a 300 character probe excerpt.
5. The report table has 8 rows (S1 to S8). The order names 6, and its required literals are still met.
6. The server seeds a missing store at startup. This comes from the README, not the order.
7. The base ref already holds an implementation and 83 passing offline tests. The owner should confirm that this refire is meant to verify and complete that code (mainly the live S5 run, now that CF_AIG_TOKEN reaches the line step), not rebuild it.

Approval belongs to another station.
{"model": "claude-opus-5-5"}
