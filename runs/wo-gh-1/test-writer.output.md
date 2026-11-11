# test-writer output: wo-gh-1

Spec: .openspec/specs/onto-brain/spec.md. Project check: `python3 -m unittest discover -s tests -v`.

## Baseline and result

- Baseline at the base ref: no tests/ directory, 0 tests. No existing test was edited, skipped or deleted.
- Added: 63 offline tests in 8 test files, 3 helper modules and the S5 live check script.
- Run at handoff (no src/, no data/ yet), summary lines verbatim:

```
Ran 63 tests in 6.637s

FAILED (failures=63)
```

Every one of the 63 is a failure, not an error. The causes are: `onto_brain.<module> is not implemented yet` (45), `data/seed.json does not exist yet` / `data/ontology.json does not exist yet` (12), `src/` modules absent (3), the `onto_brain.server --help` CLI missing (1), and the live check unable to import onto_brain (2). Each one is the missing artifact, so each fails for the right reason.

## Files added (all new, under tests/)

- ob_helpers.py: sys.path setup, temp store fixtures, an HTTP client that checks the JSON content type and that no traceback appears, and seed derived expectations computed at run time (entities, components, reference BFS).
- fake_extractor.py: the deterministic R5 fake extractor. It returns the real `onto_brain.extraction.ExtractionResult`.
- stub_gateway.py: a local 127.0.0.1 stub of the workers-ai route. It records requests and can answer 200 with given content, answer with a given status, or close the connection.
- test_ontology.py, test_store.py, test_curation.py, test_seed.py, test_queries.py, test_server.py, test_extraction.py, test_layout.py.
- live_s5_check.py: the S5 live check (`python3 tests/live_s5_check.py`). The offline suite does not discover it.

## Library contract the tests pin (builder must implement these names)

The spec fixes behaviour but not Python names. This is the minimum the tests call. It is also in the ob_helpers.py docstring.

- ontology: `load_ontology(path)` returns an object with `.entity_types` and `.relations[name]`. Each relation exposes `subject_types`, `object_types` and `functional`, as attributes or as dict keys. On failure it raises `OntologyError`. The data/ontology.json keys are `entity_types`, `relations`, `subject_types`, `object_types`, `functional`.
- store: `Store(path)`. The store file has `memories` (list), `nodes` (name to `{"type": T}` or `T`) and `edges` (list).
- curation: `contribute_triple(store, ontology, contributor, triple_dict)` and `contribute_text(store, ontology, contributor, text, extractor)`.
- extraction: `ExtractionResult(model, raw_output, candidates, extraction_error, dropped=0, http_status=None)`. `WorkersAIExtractor(ontology)` is called as `extractor(text)` and reads its environment variables at call time.
- queries: `dossier(store, name)`, `path(store, a, b)`, `ask(store, entity, relation)`. An unknown entity raises `EntityNotFound`, with the name in the message.
- seed: `load_seed(store, ontology, seed_path)` returns a list of R3 results. data/seed.json is either a list of fact objects or `{"facts": [...]}`.
- server: `make_server(store_path, port=0, host="127.0.0.1", extractor=None)` returns an http.server server. It seeds a missing store. `main` handles `--help`, `--store` and `--port`.
- The text memory record lists its candidate ids under any key; the test only requires that some field equals the list.

## Scenario to test map

| Scenario | Tests |
|---|---|
| S1 a | test_ontology: test_S1a_loads_exact_types_and_relations |
| S1 b | test_ontology: test_S1b_undeclared_type_in_relation_fails_closed, test_S1b_undeclared_subject_type_fails_closed |
| S1 c | test_ontology: test_S1c_invalid_json_fails_closed, test_S1c_missing_entity_types_fails_closed, test_S1c_missing_relations_fails_closed |
| S2 a | test_store: test_S2a_accepted_with_provenance_and_exact_store_shape, test_S2_missing_store_is_empty_until_first_write |
| S2 b | test_server: test_S2b_post_triple_then_dossier_with_citations, test_S2_server_seeds_missing_store_at_startup |
| S2 c | test_store: test_S2c_memory_ids_are_gapless_in_arrival_order; consecutive ids also asserted in test_S2b |
| S3 a to f | test_curation: test_S3a, S3b, S3c (+ relation checked before types), S3d, S3e (+ RELATION_NOT_ALLOWED before TYPE_MISMATCH), S3f (+ repeat without types), test_S3_existing_entity_without_type_is_accepted |
| S3 g | test_server: test_S3g_quarantine_lists_violations_not_duplicates |
| S3 h | test_server: test_S3h_malformed_requests_get_machine_readable_errors, test_S3h_non_object_body_and_non_string_field, test_S3_quarantined_contribution_is_200_over_http |
| S4 | test_curation: test_S4_reports_to_conflict_keeps_accepted_fact, test_S4_owns_conflict_keeps_accepted_fact, test_S4_non_functional_relation_allows_second_object |
| S5 a, b, d | tests/live_s5_check.py (live only: preflight, pinned model, server with WorkersAIExtractor, both texts, per triple outcomes, token redaction and store check) |
| S5 c | test_layout: test_S5c_missing_token_reports_not_run, test_S5c_non_200_probe_reports_status_and_excerpt_without_token (offline, against the local stub) |
| S6 a, b | test_seed: test_S6a_seed_file_meets_r7_rules, test_S6a_load_into_empty_store_accepts_all_in_file_order, test_S6b_second_load_adds_nothing_and_records_duplicates |
| S6 c, d, f | test_queries: test_S6c_dossier_of_seeded_person, test_S6d_path_through_two_or_more_edges, test_S6d_path_to_self, test_S6f_ask_person_member_of, test_S6f_ask_team_works_on_is_empty; test_server: test_S6f_ask_over_http |
| S6 e | test_server: test_S6e_no_path_is_200_over_http; test_queries: test_S6e_no_path_between_components_library |
| S6 g | test_queries: test_S6g_unknown_entity_not_found; test_server: test_S6g_unknown_entity_is_404_over_http |
| S7 a | test_extraction: test_S7a_text_candidates_take_the_r3_path, test_S7a_failed_fake_extraction_records_extraction_failed; test_server: test_S7a_post_contribute_text_with_fake_extractor |
| S7 b | test_extraction: test_S7b_request_shape_route_auth_model_and_prompt, test_S7b_model_override_from_env, test_S7b_base_derived_from_anthropic_base_url |
| S7 c | test_extraction: test_S7c_status_500_is_http_error, _prose_content_is_non_json_output, _json_object_not_list_is_non_json_output, _closed_connection_is_call_failed, _token_missing_sends_no_request, _token_missing_contribution_records_failure, _no_base_is_gateway_not_configured |
| S7 d | test_extraction: test_S7d_fenced_json_list_yields_candidates, test_S7d_invalid_element_is_dropped_and_counted |
| S8 a to d | test_layout: test_S8a, test_S8b, test_S8c, test_S8d |
| S8 e | test_extraction: test_S8e_token_absent_from_store_and_result_after_success; also asserted after every failing S7 c contribution |

## Not covered, and notes

- S5 a/b/d live: the offline suite cannot cover these. The live check script exists, but in this environment CF_AIG_TOKEN is unset, so it can only report NOT RUN. The builder runs it and reports the result. The script removes ONTOBRAIN_EXTRACTOR_MODEL from its own environment and exits 1 if the answering model is not the pinned id. It never substitutes another model.
- Seed dependent expectations are computed from data/seed.json at run time: N, the chosen Person, Team and Document, the components, and the shortest path. The S6 d exact chain is asserted only when the shortest path is unique. Otherwise the test checks shortest length, chain order, citations and that repeated calls give the same answer.
- The S3 d, S3 e and S4 cases need the seed to contain a Team, a Person, a Document, a reports_to fact and an owns fact. R7 already guarantees all of these.
- tests/live_s5_check.py imports onto_brain first, so the two S5 c harness tests fail before the build. They should pass once the package exists.

Approval belongs to another station.
