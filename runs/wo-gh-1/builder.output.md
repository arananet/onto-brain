# builder output: wo-gh-1

## Summary

The implementation of OntoBrain v1 (src/onto_brain/, data/ontology.json, data/seed.json, README Quickstart) is already in the tree at the base ref 0a55e11. This station made no source change. I read the spec and the tests, then checked every module against R1 to R8 clause by clause. I found no unmet clause, so changing code would only have added risk. This report documents verification on the final tree.

## Changed files

- runs/wo-gh-1/builder.output.md (this report). No file under src/, data/, tests/ or README.md was changed by this station. `git diff --stat HEAD -- tests src data README.md` prints nothing. The only new test file in the tree, tests/test_spec_supplement.py, comes from the test-writer station.

## Scenario table

| scenario | status | where it is satisfied | evidence |
|---|---|---|---|
| S1 | RUN | ontology.py load_ontology (fails closed on bad JSON, missing keys, undeclared type; message names relation and type) | test_ontology.py, test_spec_supplement.py S1 tests: OK |
| S2 | RUN | store.py (atomic temp file plus os.replace, lock per store path), curation.py step 5, server.py POST /contribute/triple, queries.py dossier | test_store.py, test_server.py S2b, supplement S2 tests: OK; manual curl got accepted M-0014 after a 13 fact seed |
| S3 | RUN | curation.py _validate steps 1 to 3; server.py MALFORMED_BODY, MISSING_FIELD, MISSING_PARAMETER, NOT_FOUND | test_curation.py S3a to S3f, test_server.py S3g, S3h: OK; manual curl `{not json` returned 400 MALFORMED_BODY |
| S4 | RUN | curation.py _validate step 4 | test_curation.py S4: OK; manual curl (Ben Okafor reports_to Chen Wei) returned quarantined_conflict FUNCTIONAL_CONFLICT refers_to M-0003, and ask still returns only M-0003 |
| S5 | NOT RUN | extraction.py WorkersAIExtractor | live check below: CF_AIG_TOKEN is not set in this environment, so no probe request was sent |
| S6 | RUN | queries.py dossier, path (BFS, neighbours in ascending memory id), ask; seed.py | test_seed.py, test_queries.py, test_server.py S6e to S6g: OK; manual curl got NO_PATH across components and ENTITY_NOT_FOUND (404) for Nobody Here |
| S7 | RUN | extraction.py (fence stripping, dropped count, error codes, token redaction), curation.py contribute_text | test_extraction.py against tests/stub_gateway.py on 127.0.0.1: OK |
| S8 | RUN | layout per R8; `PYTHONPATH=src python3 -m onto_brain.server --help` names 8765 | test_layout.py: OK; scan for U+2013 or U+2014 in src, tests, data, README found none |

## Offline suite (project check)

Command: `PYTHONPATH=src:. python3 -m unittest discover -s tests`

```
Ran 83 tests in 16.562s

OK
```

Spec form, with no environment variables: `python3 -m unittest discover -s tests -v`

```
Ran 83 tests in 16.449s

OK
```

No test was edited, skipped or deleted. Protected files under tests/ are unchanged compared with the base ref.

## S5 live preflight evidence

Command: `env -u ONTOBRAIN_EXTRACTOR_MODEL python3 tests/live_s5_check.py` (exit 0)

```
pinned model: @cf/meta/llama-3.1-8b-instruct
S5 NOT RUN: missing CF_AIG_TOKEN; probe HTTP status: none; probe body excerpt: (no request sent)
```

- probe HTTP status: none (no request sent, because CF_AIG_TOKEN is unset in this environment)
- pinned model id: @cf/meta/llama-3.1-8b-instruct
- outcome: S5 NOT RUN. The gateway base can be derived (ANTHROPIC_BASE_URL ends in /anthropic), but the token is missing. I did not substitute or retry another model, and I made no live call. No raw extraction exists to report.

## Manual exercise (as a user)

I started the server on a temp store with `PYTHONPATH=src python3 -m onto_brain.server --store <tmp>/s.json --port 18765`. On startup it seeded 13 facts. Over curl I checked:
- POST /contribute/triple (Lena Ortiz member_of Data Platform): accepted, M-0014.
- A functional conflict: quarantined_conflict.
- A malformed body: 400.
- GET /path within a component (Ben Okafor to Project Atlas): found, with cited edges.
- GET /path across components: NO_PATH.
- GET /ask: one cited fact.
- GET /entity/Nobody%20Here: 404 ENTITY_NOT_FOUND.
- GET /quarantine: listed the conflict record.

## Open points and notes

- S5 has not been run live. It needs CF_AIG_TOKEN in the environment and then `python3 tests/live_s5_check.py` (see the spec, S5).
- The server answers with `Content-Type: application/json; charset=utf-8`. The media type is application/json as R4 requires. The charset parameter is an addition, which I note for the reviewer.
- Unexpected exceptions become 500 INTERNAL_ERROR, a code R4 does not list. It exists only so that no traceback can leak, and no scenario reaches it.
- The quality charter (physical_product) and the visual verification step do not apply: this order has no visual output. For that reason no comparison evidence file was written.

Approval belongs to another station.
{"model": "claude-opus-5-5"}
