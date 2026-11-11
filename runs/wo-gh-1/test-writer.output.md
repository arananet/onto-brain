# test-writer output: wo-gh-1

## Changed files
- tests/test_s5_harness.py (new; the name does not exist at base ref 4ebe606). No protected file under tests/ was created over, modified or deleted: `git diff --quiet HEAD -- tests` passes and `git status --short tests/` shows only this new file.

## Situation at the base ref
The base ref already holds the implementation (src/onto_brain/, data/) and 13 protected tests/ files covering S1 to S8. The spec revision in this run only changed the base ref wording (0a55e11 to 4ebe606) and added test_spec_supplement.py to the protected list. No requirement or scenario changed. Baseline: `Ran 83 tests` / `OK`.

So the new tests cannot fail "before the build", because the build is already in the tree. To show they can fail for the right reason, I ran mutation checks instead (see below).

## Gap found
The protected suite covers S5 only through the two NOT RUN branches of tests/live_s5_check.py (missing token, probe 401). These parts of S5 had no offline test: the RUN branch (S5 b), the rule against substituting a model (S5 d), keeping the token out of RUN output (S5 d), and the remaining NOT RUN branches (S5 c: missing base, probe call failure, no extraction call after a failed probe). All other scenario clauses already have at least one named test. R4 JSON Content-Type is checked on every answer by ob_helpers.TempDirCase.http.

## Scenario to test map

| scenario | protected base tests (unchanged) | added in tests/test_s5_harness.py |
|---|---|---|
| S1 | test_ontology.py S1a, S1b (x2), S1c (x3); test_spec_supplement.py S1b (x2) | none needed |
| S2 | test_store.py S2a, S2c, S2; test_server.py S2b, S2; test_spec_supplement.py S2a (x2), S2c, S2 (x2) | none needed |
| S3 | test_curation.py S3a to S3f; test_server.py S3g, S3h (x2), S3; test_spec_supplement.py S3f, S3h (x3) | none needed |
| S4 | test_curation.py S4 (reports_to, owns, non functional); test_spec_supplement.py S4 | none needed |
| S5 | test_layout.py test_S5c_missing_token_reports_not_run, test_S5c_non_200_probe_reports_status_and_excerpt_without_token | test_S5b_probe_200_runs_with_pinned_model_and_reports_per_triple_outcomes, test_S5d_extractor_model_override_is_never_substituted, test_S5d_token_echoed_by_model_never_reaches_output, test_S5c_missing_base_reports_not_run_naming_the_variable, test_S5c_probe_connection_failure_reports_not_run_and_sends_nothing_more, test_S5c_probe_500_stops_before_any_extraction_call |
| S6 | test_seed.py S6a (x2), S6b; test_queries.py S6c to S6g; test_server.py S6e, S6f, S6g; test_spec_supplement.py S6c, S6d (x2) | none needed |
| S7 | test_extraction.py S7a to S7d; test_server.py S7a; test_spec_supplement.py S7a, S7c (x2) | none needed |
| S8 | test_layout.py S8a to S8d; test_extraction.py S8e; test_spec_supplement.py S8e (x2) | none needed |

The new tests run the real tests/live_s5_check.py as a subprocess. It drives the real onto_brain server, WorkersAIExtractor and the R3 path, against tests/stub_gateway.py on 127.0.0.1 reached through ONTOBRAIN_GATEWAY_BASE. No external network is used and no real token is needed.

## Not covered offline
- S5 live run itself: by spec it is a live network check (python3 tests/live_s5_check.py) and is reported by the builder, not the offline suite. This station made no live call.
- R5 30 second timeout: not tested, because pinning it would add a 30 second wait to the suite. CALL_FAILED on a closed connection is covered by S7c.

## Counts
- Baseline: 83 tests, OK.
- Added: 6 tests in one new file. Edited: none. Skipped or deleted: none.
- Final: 89 tests.

## Project check (final tree)
`PYTHONPATH=src:. python3 -m unittest discover -s tests`

```
Ran 89 tests in 19.494s

OK
```

The suite also passes with an empty environment (`env -i PATH=$PATH python3 -m unittest discover -s tests`: `Ran 89 tests`, `OK`).

## Fail evidence (mutation check)
Each mutation was applied to a throwaway copy of src/, data/ and tests/. The real tree was not touched. I then ran test_s5_harness in the copy:

| mutation in a temp copy | new test that failed |
|---|---|
| live_s5_check.py no longer unsets ONTOBRAIN_EXTRACTOR_MODEL (model substitution) | test_S5d_extractor_model_override_is_never_substituted |
| extraction.py _redact no longer removes the token | test_S5d_token_echoed_by_model_never_reaches_output |
| curation.py skips the RELATION_NOT_ALLOWED return | test_S5b_probe_200_runs_with_pinned_model_and_reports_per_triple_outcomes |
| live_s5_check.py probe names another model | test_S5b..., test_S5d_extractor_model_override..., test_S5c_probe_connection_failure... |
| live_s5_check.py continues after a non 200 probe | test_S5c_probe_500_stops_before_any_extraction_call |

In each run the tests not named in that row passed.

## Notes
- The stub answers every request with the same content, so the second S5 text gets the first text's candidates. The RUN test therefore expects duplicate outcomes for its first two triples on the second text. The real live run will report what the model actually extracts.
- Standard library only; no em or en dash in the new file.

Approval belongs to another station.
{"model": "claude-opus-5-5"}
