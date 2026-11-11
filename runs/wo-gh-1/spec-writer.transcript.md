I made one correction to the spec at `.openspec/specs/onto-brain/spec.md`; the rest was already complete. My notes for the next stations are in `runs/wo-gh-1/spec-writer.output.md`.

**What was wrong:** the spec said no files under `tests/` exist at the base ref (commit 0a55e11). They do: 12 are already tracked.
- The eight `test_*.py` files.
- `fake_extractor.py`, `stub_gateway.py`, `ob_helpers.py` and `live_s5_check.py`.

The work order forbids changing any file under `tests/` that exists at the base ref, so the old wording would have pointed the builder at files it must not touch.

**What I changed:**
- **R8:** the existing test files are now named as protected, and the code must pass them as they are. Any new test has to be a new file with a name not used at the base ref, and it must import the real code.
- **Allowed write set:** the false sentence is gone. It now lists the 12 protected files by name and allows only new files under `tests/`. If a protected test disagrees with the spec, the builder reports the clause and the test instead of editing it.

Requirement ids R1 to R7 and scenarios S1 to S8 are unchanged. I checked the work order line by line against the spec and nothing in it is missing. The order's required literals (S1 to S6 and "tests") are covered by the builder report section. The spec contains no em or en dashes.

The base ref already contains the full `src/onto_brain/` code and both data files. I ran the offline suite there and got `Ran 63 tests ... OK`.

**Decisions for you:**
1. When `ONTOBRAIN_GATEWAY_BASE` is unset, the spec works out the gateway address from `ANTHROPIC_BASE_URL`, the same way `tools/codex_station.py` does. The order only mentions the override.
2. Free-text records get two outcomes, `extracted` and `extraction_failed`, and each extracted triple gets its own record linking back to the text (`source_memory_id`).
3. S5 counts as RUN when the probe returns 200 and the live call was made. How well the model extracted is reported as observed.
4. I chose these numbers: a seed of 8 to 12 entities and 10 to 14 facts (the order says "about 10" and "about 12"), a 30-second timeout, and a 300-character probe excerpt.
5. The builder report table has eight rows (S1 to S8); the order names six.
6. The server seeds a missing store at startup. That comes from the README, not the order.
7. Since the code and passing tests already exist, please confirm this refire is meant to check and finish that code rather than rebuild it.

Approval belongs to another station.