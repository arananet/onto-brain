I updated the spec in place at `.openspec/specs/onto-brain/spec.md` and wrote the station output to `runs/wo-gh-1/spec-writer.output.md`. The spec already covered everything in the work order, so this pass only fixed two errors in which test files are protected.

**What changed (R8 and the Allowed write set):**
- **Wrong base commit.** The spec said the base was commit `0a55e11`, but that commit doesn't exist in this repo. The run actually started from `4ebe606`, so the spec now names that.
- **One protected test was missing from the list.** `tests/test_spec_supplement.py` already exists at the base commit but wasn't listed as protected. The work order forbids changing any test file that exists at the base, so it's now on the list, which makes 13 files.

No requirement or scenario was added, removed or reworded (R1 to R8, S1 to S8).

**Checks:** at the base commit, the offline suite (`python3 -m unittest discover -s tests`, run with no environment variables) prints "Ran 83 tests" and then OK. The spec contains no em or en dash.

**Decisions for you:**
1. If `ONTOBRAIN_GATEWAY_BASE` isn't set, the spec works out the gateway address from `ANTHROPIC_BASE_URL`, the way `tools/codex_station.py` does. The work order only mentions the override.
2. The spec adds two outcomes for free-text records, `extracted` and `extraction_failed`. Each extracted triple also gets its own memory record that points back to the text record (`source_memory_id`).
3. S5 counts as RUN only when the gateway probe answers 200 and the live call was actually made. How well the model extracted is reported as observed, not adjusted.
4. I picked some numbers the order didn't give exactly:
   - a seed of 8 to 12 entities and 10 to 14 facts, where the order says "about 10" and "about 12"
   - a 30 second timeout on the model call
   - a 300 character excerpt of the probe response
5. The builder report table has 8 rows (S1 to S8). The order asks for 6, and the extra rows still meet its required strings.
6. The server loads the seed when it starts with no store file. That comes from the README, not the order.
7. The repo already holds an implementation that passes all 83 tests. Please confirm this rerun is meant to check and finish that code, mainly the live S5 run now that `CF_AIG_TOKEN` reaches the line step, rather than rebuild it.

Approval belongs to another station.