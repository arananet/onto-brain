# test-writer output: wo-gh-1

## Changed files
- tests/test_spec_supplement.py (new; name not present at base ref 0a55e11). No protected tests/ file was created over, modified or deleted (`git status --short tests/` shows only this file as untracked).

## Situation at the base ref
The base ref already carries the implementation (src/onto_brain/, data/) and 12 protected tests files covering S1 to S8. Baseline: `Ran 63 tests` / `OK`. The new tests therefore add coverage for spec clauses the protected suite leaves open; they cannot fail "before the build" because the build is already in the tree (see Fail evidence below for how their ability to fail was checked instead).

## Scenario to test map
Protected base tests (unchanged) plus the new file:

| scenario | protected base tests | added in tests/test_spec_supplement.py |
|---|---|---|
| S1 | test_ontology.py S1a, S1b, S1c | test_S1b_unmodified_copy_loads_positive_control, test_S1b_undeclared_type_inside_object_list_fails_closed |
| S2 | test_store.py S2a, S2c; test_server.py S2b | test_S2a_no_temp_file_after_mixed_outcomes, test_S2a_memory_records_hold_payload_as_received_and_reason_only_when_quarantined, test_S2c_concurrent_http_contributions_get_unique_gapless_ids, test_S2_server_flags_store_and_port, test_S2_server_env_store_and_port (R4 --store/--port and ONTOBRAIN_STORE/ONTOBRAIN_PORT, startup seeding via the real CLI) |
| S3 | test_curation.py S3a to S3f; test_server.py S3g, S3h | test_S3f_duplicate_over_http_is_200_with_refers_to, test_S3h_missing_parameters_on_path_and_ask, test_S3h_each_missing_triple_field_is_named, test_S3h_malformed_text_body_and_unknown_methods |
| S4 | test_curation.py S4 (reports_to, owns) | test_S4_conflict_over_http_keeps_fact_and_original_repeat_is_duplicate |
| S5 | test_layout.py S5c offline harness tests; live check is tests/live_s5_check.py | none: S5 is a live network check by spec and is not part of the offline suite. Not run by this station (no live call made here). |
| S6 | test_seed.py S6a, S6b; test_queries.py S6c to S6g; test_server.py S6e to S6g | test_S6d_tie_between_shortest_paths_follows_ascending_memory_id, test_S6d_path_over_http_matches_library, test_S6c_dossier_over_http_matches_library_and_includes_object_side |
| S7 | test_extraction.py S7a to S7d; test_server.py S7a | test_S7c_failed_extraction_appends_exactly_one_record_and_keeps_http_status, test_S7a_candidate_duplicate_of_seed_takes_r3_path, test_S7c_failed_extraction_over_http_is_200_extraction_failed |
| S8 | test_layout.py S8a to S8d; test_extraction.py S8e | test_S8e_token_echoed_by_model_is_not_stored_or_returned, test_S8e_token_absent_after_http_error_over_server |

## Counts
- Baseline: 63 tests, OK.
- Added: 20 tests in one new file. Edited: none. Skipped or deleted: none.
- Final: 83 tests.

## Project check (final tree)
`PYTHONPATH=src:. python3 -m unittest discover -s tests`

```
Ran 83 tests in 18.138s

OK
```

## Fail evidence (mutation check)
Since the implementation already exists, I checked that the new tests can fail by running them against throwaway copies of the repo, each with one deliberate defect (the real tree was not touched):

| mutation in a temp copy | new test that failed |
|---|---|
| queries.py: BFS sorts edges by name, not memory id | test_S6d_tie_between_shortest_paths_follows_ascending_memory_id |
| extraction.py: model content no longer redacted | test_S8e_token_echoed_by_model_is_not_stored_or_returned |
| server.py: ONTOBRAIN_PORT ignored | test_S2_server_env_store_and_port |
| curation.py: HTTP status not recorded on text memory | test_S7c_failed_extraction_appends_exactly_one_record_and_keeps_http_status |
| curation.py: reason dropped from quarantined memory record | test_S2a_memory_records_hold_payload_as_received_and_reason_only_when_quarantined |

The other 19 tests passed in each run. A sixth mutation (dropping empty payload values) went undetected because no test triple carries an empty value. It is outside the spec's scenarios and is noted here only for transparency.

## Notes and open points
- The S2c concurrency test fires 12 parallel POSTs. The current server is a single threaded HTTPServer, so the test checks the contract (unique, gapless ids under concurrent clients) but does not stress the store lock itself.
- "with the status recorded" (R5 HTTP_ERROR) does not name a field, so the test checks that some field of the text memory holds 500 instead of pinning a key name.
- Guardrails respected: standard library only; offline (local stub on 127.0.0.1, no token needed); no em or en dash in the new file.

Approval belongs to another station.
{"model": "claude-opus-5-5"}
