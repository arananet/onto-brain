# Test writer output: wo-gh-2

## Decision: no new test files

The spec (.openspec/specs/onto-brain-s5-repin/spec.md) puts "New offline tests" out of scope and leaves every path under tests/ outside the allowed write set except tests/live_s5_check.py, which AR4 says must stay byte identical to the base ref. The operator commit 3124c81 already changed the protected tests to expect the new pin (owner decision D1). The spec and work order outrank this station's own definition of done, so this station adds no test file and edits none. The existing tests below are the fail-first tests for this order.

## Baseline (base ref 3124c81, working tree unchanged under src/ and tests/)

Command: `PYTHONPATH=src:. python3 -m unittest discover -s tests`, run with CF_AIG_TOKEN, ONTOBRAIN_GATEWAY_BASE, ANTHROPIC_BASE_URL and ONTOBRAIN_EXTRACTOR_MODEL unset.

    Ran 90 tests in 19.391s
    FAILED (failures=5)

Tests added: 0. Tests edited: 0. Tests deleted or skipped: 0. `git diff --stat 3124c81 -- tests/ src/` is empty.

The five failures are the ones the spec names, and each fails because the default model is still the old one. None fails from an import error or a broken environment:

| Test | Failure at base |
|---|---|
| test_extraction.S7WorkersAIRequestTest.test_S7b_request_shape_route_auth_model_and_prompt | '@cf/meta/llama-3.1-8b-instruct' != '@cf/meta/llama-3.2-3b-instruct' |
| test_extraction.S8TokenNeverStoredTest.test_S8e_token_absent_from_store_and_result_after_success | same model mismatch |
| test_s5_harness.S5HarnessRunTest.test_S5b_probe_200_runs_with_pinned_model_and_reports_per_triple_outcomes | the check exits 1: probe 200, then "answer model: @cf/meta/llama-3.1-8b-instruct" differs from PINNED (S5 d) |
| test_s5_harness.S5HarnessRunTest.test_S5d_extractor_model_override_is_never_substituted | exits 1, same cause |
| test_s5_harness.S5HarnessRunTest.test_S5d_token_echoed_by_model_never_reaches_output | exits 1, same cause |

## Scenario to test map

| Scenario | Evidence |
|---|---|
| S5 a (preflight, pinned model printed) | test_layout.S5HarnessOfflineTest.test_S5c_missing_token_reports_not_run (prints the pinned id), test_layout.S5HarnessOfflineTest.test_S5c_non_200_probe_reports_status_and_excerpt_without_token (the stub receives probe body model @cf/meta/llama-3.2-3b-instruct), test_s5_harness test_S5b (cf-aig-authorization header checked) |
| S5 b (RUN path, answer model equals pin, per triple outcomes) | test_s5_harness.S5HarnessRunTest.test_S5b_probe_200_runs_with_pinned_model_and_reports_per_triple_outcomes (fails at base) |
| S5 c (NOT RUN branches) | test_layout test_S5c_missing_token_reports_not_run, test_S5c_non_200_probe_reports_status_and_excerpt_without_token; test_s5_harness.S5HarnessNotRunTest test_S5c_missing_base_reports_not_run_naming_the_variable, test_S5c_probe_connection_failure_reports_not_run_and_sends_nothing_more, test_S5c_probe_500_stops_before_any_extraction_call (pass at base) |
| S5 d (no substitution, token never shown) | test_s5_harness test_S5d_extractor_model_override_is_never_substituted, test_S5d_token_echoed_by_model_never_reaches_output (fail at base) |
| S5 live run | Not an offline test. The builder runs `python3 tests/live_s5_check.py` and quotes its stdout in runs/wo-gh-2/builder.output.md (AS4). |
| S7 b (amended, AR1) | test_extraction.S7WorkersAIRequestTest.test_S7b_request_shape_route_auth_model_and_prompt (fails at base); test_extraction test_S8e also asserts the result model |
| AS1 (AR1, one-line diff) | Gate command in the spec: `grep -n '^DEFAULT_MODEL' src/onto_brain/extraction.py` and `git diff 3124c81 -- src/onto_brain/extraction.py`. Behaviour is covered by S7 b above. |
| AS2 (AR2, AR3, AR4) | Gate commands: `git diff --stat 3124c81 -- tests/` lists nothing; grep on tests/live_s5_check.py. AR2 also by test_layout test_S5c_non_200_probe (probe body model). Holds at base. |
| AS3 (AR5, suite green, at least 90 tests) | The project check command itself. It must end "Ran N tests" with N >= 90 and "OK". Base: 90 tests, FAILED (failures=5). |
| AS4 (AR6, live honesty) | Builder report evidence only, no offline test possible (needs the live gateway). |
| AS5 (AR7, report literals) | Checks gate required_literals on runs/wo-gh-2/builder.output.md. No offline test, because the report does not exist before the build. |
| AS6 (AR8, token, dashes) | test_s5_harness test_S5d_token_echoed_by_model_never_reaches_output, test_layout test_S8c_no_em_or_en_dash, test_extraction test_S8e; plus the gate's grep for the token value |

## Gaps, not covered by an offline test

- AR3 (probe sends User-Agent: onto-brain/1): no offline test asserts the probe's User-Agent header. The stub does record headers (`lower_headers`), so a test would be easy to write, but the spec forbids new tests and AR3 already holds at base (tests/live_s5_check.py line 50), so such a test could not fail first anyway. AS2's grep is the check. I recommend a follow-up order that adds this assertion to the protected suite.
- AS1, AS2, AS5 and the S5 live run are gate checks or report checks by design (git diff, grep, live stdout). They cannot be offline unit tests.

## Handoff to the builder

The only change needed to make the suite pass is `DEFAULT_MODEL = "@cf/meta/llama-3.2-3b-instruct"` in src/onto_brain/extraction.py. Expected result after the build: Ran 90 tests, OK.
{"model": "claude-opus-5-5"}
