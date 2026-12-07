I didn't add or change any test files. The existing tests already serve as the fail-first tests for this order. The project check still fails, as expected before the build: `Ran 90 tests in 19.391s` / `FAILED (failures=5)`.

**Why no new tests:** the spec puts new offline tests out of scope and keeps everything under `tests/` read-only. The one exception is `tests/live_s5_check.py`, and the spec says it must stay byte-identical. The operator commit 3124c81 already changed the test literals to the new pin. The spec and work order outrank my station's own definition of done, so I followed them.

**Baseline:** I ran the project check with the four environment variables unset. 90 tests ran and 5 failed. All five fail for the right reason: `DEFAULT_MODEL` is still `@cf/meta/llama-3.1-8b-instruct`, and none fails from an import or setup error.
- `test_S7b_request_shape_route_auth_model_and_prompt` and `test_S8e_token_absent_from_store_and_result_after_success` fail on a model mismatch: `'@cf/meta/llama-3.1-8b-instruct' != '@cf/meta/llama-3.2-3b-instruct'`.
- `test_S5b_probe_200_runs_with_pinned_model_and_reports_per_triple_outcomes`, `test_S5d_extractor_model_override_is_never_substituted` and `test_S5d_token_echoed_by_model_never_reaches_output` fail because the live check exits 1. The probe answers 200, but the answer model is the old one, not the pinned one.

Tests added 0, edited 0, deleted or skipped 0. `git diff --stat 3124c81 -- tests/ src/` is empty.

**Scenario to test map** (full table in `runs/wo-gh-2/test-writer.output.md`):

| Scenario | Covered by |
|---|---|
| S5 a | `test_layout` `test_S5c_*`, which check the printed pin and the probe body model |
| S5 b | `test_s5_harness` `test_S5b_*` (fails now) |
| S5 c | 5 existing NOT RUN tests (pass now) |
| S5 d | `test_s5_harness` `test_S5d_*` ×2 (fail now) |
| S7 b | `test_extraction` `test_S7b_*` (fails now), plus `test_S8e_*` (fails now) |
| AS3 | the project check itself |
| AS6 | `test_S5d_token_echoed_*`, `test_S8c_no_em_or_en_dash`, `test_S8e_*` |

**Not covered by an offline test:**
- **AR3, the probe's User-Agent header:** no test checks it. It already holds in the base code, so a new test couldn't fail first, and the spec forbids new tests anyway. AS2's grep checks it instead; I recommend a follow-up order that adds a test for it.
- **AS1, AS2, AS4, AS5 and the live S5 run:** by design these are checked by `git diff`, grep or the builder report's live output, not by unit tests.

**For the builder:** the only change needed is `DEFAULT_MODEL = "@cf/meta/llama-3.2-3b-instruct"` in `src/onto_brain/extraction.py`. After that, the suite should report 90 tests, OK.

The output file contains no em or en dash characters (checked).