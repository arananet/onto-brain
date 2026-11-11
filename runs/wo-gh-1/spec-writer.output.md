# spec-writer output: wo-gh-1

Spec: .openspec/specs/onto-brain/spec.md (revised in place). This file is the only other file written.

I checked the work order line by line against the spec. Every part of the order is in the spec: R1 to R8, the scenario accounting, the S5 honesty rule and the guardrails (stdlib only, no database or framework, no MCP, offline tests, protected tests/, no dashes, review file, no merge or deploy, human gate). The order's required_literals (S1 to S6, "tests") are covered by the builder report contract.

## Changed in this pass
- R8: the spec said the mirror tests were still to be written. In fact the base ref (commit 0a55e11) already tracks 12 files under tests/: the eight test_*.py files, fake_extractor.py, stub_gateway.py, ob_helpers.py and live_s5_check.py. R8 now says these files are protected and the source must pass them as they are. Any new test must be a new file with a name not used at the base ref, and it must import the real modules.
- Allowed write set: removed the false sentence "No file under tests/ exists at the base ref". It now lists the 12 protected test files by name and allows only new tests/ files. If a protected test contradicts the spec, the builder reports the clause and the test instead of editing the test. This puts the order's rule "do not create, modify, or delete any file under tests/ that exists at the base ref" into concrete terms.

Unchanged ids: R1 to R7, and S1 to S8. No requirement or scenario was added or removed.

Note: the src/onto_brain/ modules and data/*.json are also at the base ref. A quick run at the base gives "Ran 63 tests ... OK". The allowed write set keeps the src and data files writable.

## Open for the owner (carried over, still undecided)
1. When ONTOBRAIN_GATEWAY_BASE is unset, the spec derives the base from ANTHROPIC_BASE_URL (the tools/codex_station.py convention). The order names only the override.
2. Text records add the outcomes extracted and extraction_failed. Each candidate gets its own triple record with source_memory_id.
3. S5 counts as RUN when the preflight returns 200 and the live call was made. Model quality is reported as observed.
4. These numbers were chosen by the spec writer: a seed of 8 to 12 entities and 10 to 14 facts (the order says "about 10" and "about 12"), a 30 s timeout, and a 300 character probe excerpt.
5. The report table has 8 rows (S1 to S8). The order names 6, and its required literals are still met.
6. The server seeds a missing store at startup. This comes from the README, not the order.
7. The base ref already holds an implementation and tests. The owner should confirm that this refire is meant to verify and complete that code, not rebuild it.

Approval belongs to another station.
{"model": "claude-opus-5-5"}
