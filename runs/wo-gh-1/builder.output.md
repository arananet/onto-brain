# builder output: wo-gh-1

## Summary

The OntoBrain v1 implementation (src/onto_brain/, data/ontology.json, data/seed.json, README Quickstart) was already in the tree at base ref 4ebe606. This refire exists to attempt the live S5 now that CF_AIG_TOKEN reaches the line step. CF_AIG_TOKEN is now set, and the live preflight ran. It did not answer 200, for two separate reasons, both shown below with real evidence:

1. The gateway edge rejects urllib's default `Python-urllib/3.12` User-Agent with 403 `error code: 1010`. WorkersAIExtractor had the same defect, so it would have failed against the real gateway even with a working model. I fixed this in the source (one header, see Changed files).
2. With an explicit User-Agent, the gateway answers 410: the pinned model `@cf/meta/llama-3.1-8b-instruct` was deprecated on 2026-05-30. The S5 honesty rule forbids substituting a model, so S5 is NOT RUN. The owner has to pick a new pinned model.

## Changed files

| file | change | serves |
|---|---|---|
| src/onto_brain/extraction.py | `USER_AGENT = "onto-brain/1"` constant, plus `request.add_header("User-Agent", USER_AGENT)` on the gateway call (4 lines added) | R5 live path / S5: the extractor now reaches the gateway instead of being blocked at the edge |
| tests/test_extraction_user_agent.py | new file (this name is not at the base ref). Uses the local stub gateway to assert the real WorkersAIExtractor sends a non urllib User-Agent that does not contain the token | R5 regression for the fix |
| runs/wo-gh-1/builder.output.md | this report | report contract |

No protected file under tests/ was modified: `git status --short tests` lists only the two new untracked files, tests/test_s5_harness.py (from the test-writer) and tests/test_extraction_user_agent.py. No file under data/ was changed. No dependency was added.

Fail check for the new test: I stashed only the extraction.py change and ran the test. It failed with `AssertionError: 'python-urllib' unexpectedly found in 'python-urllib/3.12'` (`FAILED (failures=1)`). With the change restored, it passes.

## Scenario table

| scenario | status | where it is satisfied | evidence |
|---|---|---|---|
| S1 | RUN | ontology.py load_ontology (fails closed, message names the relation and the type) | test_ontology.py, test_spec_supplement.py S1: OK |
| S2 | RUN | store.py (atomic write), curation.py step 5, server.py POST /contribute/triple, queries.py dossier | test_store.py, test_server.py S2b, test_spec_supplement.py S2: OK |
| S3 | RUN | curation.py validation steps 1 to 3; server.py 400 errors | test_curation.py S3a to S3f, test_server.py S3g, S3h: OK |
| S4 | RUN | curation.py step 4 (FUNCTIONAL_CONFLICT) | test_curation.py S4, test_spec_supplement.py S4: OK |
| S5 | NOT RUN | extraction.py WorkersAIExtractor; tests/live_s5_check.py | live preflight answered 403 (error code: 1010); the pinned model is deprecated upstream (410). See below |
| S6 | RUN | queries.py dossier, path (BFS), ask; seed.py | test_seed.py, test_queries.py, test_server.py S6e to S6g: OK |
| S7 | RUN | extraction.py, curation.py contribute_text | test_extraction.py and test_extraction_user_agent.py against the local stub: OK |
| S8 | RUN | layout per R8; token redaction | test_layout.py, test_extraction.py S8e: OK; scan for U+2013 or U+2014 in src, tests, data and README.md found none |

The offline harness branches of S5 (test_s5_harness.py, test_layout.py S5c) pass offline. That is harness coverage, not the live S5.

## Offline suite (project check)

Command: `PYTHONPATH=src:. python3 -m unittest discover -s tests`

```
Ran 90 tests in 21.500s

OK
```

Spec form, with an empty environment: `env -i PATH=$PATH python3 -m unittest discover -s tests -v`

```
Ran 90 tests in 21.806s

OK
```

Counts: 83 protected tests, 6 from the test-writer's tests/test_s5_harness.py and 1 new test from this station. No test was edited, skipped or deleted.

## S5 live preflight evidence

Command: `env -u ONTOBRAIN_EXTRACTOR_MODEL python3 tests/live_s5_check.py` (exit 0). CF_AIG_TOKEN was set. The base came from ANTHROPIC_BASE_URL (https://gateway.ai.cloudflare.com/.../anthropic, with /anthropic stripped).

```
pinned model: @cf/meta/llama-3.1-8b-instruct
probe HTTP status: 403
S5 NOT RUN: probe body excerpt: error code: 1010
```

- probe HTTP status: 403
- pinned model id: @cf/meta/llama-3.1-8b-instruct
- probe body excerpt: `error code: 1010`
- outcome: S5 NOT RUN. Because the probe was not 200, no extraction call was made and there is no raw extraction or per triple outcome to report.

Diagnostics. Each used the same pinned model and the same probe body as S5 a, and no other model was tried at any point. The token was sent as a header and was never printed.

- The same urllib probe with only an explicit `User-Agent: onto-brain/1.0` added got HTTP 410. The probe in live_s5_check.py (protected, so I did not edit it) sends urllib's default agent, and that is what the edge rejects with 1010.
- A curl probe got HTTP 410, body excerpt: `{"name":"AiError","internalCode":5028,"httpCode":410,"message":"AiError: Model has been deprecated: @cf/meta/infire-llama-3.1-8b-instruct was deprecated on 2026-05-30. See the model catalog for alternatives: https://developers.cloudflare.com/workers-ai/models/ ...`
- The fixed WorkersAIExtractor, run once live with the pinned model on "Lena Ortiz is a member of the Data Platform team.", returned model `@cf/meta/llama-3.1-8b-instruct`, extraction_error `HTTP_ERROR`, http_status 410 and 0 candidates. That is the R5 failure behaviour: zero candidates and a recorded error, with no invented triples.

## What is unmet or open (for the owner)

1. **S5 cannot pass with the current pin.** `@cf/meta/llama-3.1-8b-instruct` is deprecated on Workers AI and answers 410. A new pinned model is a spec and work order decision (R5 default and S5 a). I did not make it, per the honesty rule. Once the owner pins a model, DEFAULT_MODEL in extraction.py and PINNED in tests/live_s5_check.py both need updating. The second one is a protected file.
2. **The protected S5 probe will keep getting 403 1010** even after a new pin, because tests/live_s5_check.py sends urllib's default User-Agent and I may not edit it. Its probe needs an explicit User-Agent header, by owner decision or in a later order that unprotects it. The extractor itself is fixed.
3. The server answers with `Content-Type: application/json; charset=utf-8`, which adds a charset parameter to the application/json that R4 asks for. Unexpected exceptions become 500 INTERNAL_ERROR, a code R4 does not list, so that no traceback leaks. Both are carried over from earlier review notes.
4. The quality charter (physical_product) and the visual verification step do not apply, because this order has no visual output. No comparison evidence file was written.

Approval belongs to another station.
{"model": "claude-opus-5-5"}
