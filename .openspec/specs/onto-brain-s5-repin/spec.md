# OntoBrain amendment: S5 live extraction re-pin

Amends: .openspec/specs/onto-brain/spec.md (the R5 default model pin, scenario S5, scenario S7 b, the S5 report line, and the R8 protected file list for this order)
Work order: wo-gh-2
Source issue: https://github.com/arananet/onto-brain/issues/2
Base ref of this run: commit 3124c81 (the HEAD of branch anvil/run-onto-brain the line started from)
Pinned model: @cf/meta/llama-3.2-3b-instruct (the pinned_model field of work_orders/wo-gh-2.json at the base ref)
Status: fired.

## Purpose

Scenario S5 (free text contribution through the live extractor) is the one scenario of the OntoBrain spec that has never run. Run 42960079130 of wo-gh-1 proved why: the pinned model @cf/meta/llama-3.1-8b-instruct was retired upstream on 2026-05-30, and the probe script was rejected by the gateway edge for its default urllib User-Agent. This amendment re-pins R5 and S5 to the owner picked verified model and repairs the probe. It changes no other requirement of the base spec.

## Evidence

- Deprecation: with an explicit User-Agent, the probe of @cf/meta/llama-3.1-8b-instruct answers 410, body "Model has been deprecated: @cf/meta/llama-3.1-8b-instruct was deprecated on 2026-05-30" (AiError, internalCode 5028), recorded in the wo-gh-1 run evidence.
- Probe rejection: without an explicit User-Agent, the gateway edge answers 403, error code 1010. The extractor has sent User-Agent: onto-brain/1 (USER_AGENT in src/onto_brain/extraction.py) since wo-gh-1.
- Replacement probe (2026-11-10, issue 2): seven models answer 200 with real completions through the arananet-ai-gateway workers-ai route in the product's consumer form. The owner picked @cf/meta/llama-3.2-3b-instruct from that set.
- State of the base ref, verified by the spec writer: the operator commit 3124c81 already set PINNED = "@cf/meta/llama-3.2-3b-instruct" and an explicit User-Agent header onto-brain/1 in tests/live_s5_check.py. The same commit set the test literals in tests/test_extraction.py, tests/test_layout.py and tests/test_s5_harness.py to the new pin (owner decision D1 of 2026-12-06). DEFAULT_MODEL in src/onto_brain/extraction.py is still "@cf/meta/llama-3.1-8b-instruct". As a result, python3 -m unittest discover -s tests at the base ref reports "Ran 90 tests" and "FAILED (failures=5)". The failing tests are test_S7b_request_shape_route_auth_model_and_prompt, test_S8e_token_absent_from_store_and_result_after_success, test_S5b_probe_200_runs_with_pinned_model_and_reports_per_triple_outcomes, test_S5d_extractor_model_override_is_never_substituted and test_S5d_token_echoed_by_model_never_reaches_output.

## Requirements

AR1. Extractor default pin. In src/onto_brain/extraction.py, DEFAULT_MODEL equals "@cf/meta/llama-3.2-3b-instruct". This value replaces the model id named in base R5 ("The model is ... unless ONTOBRAIN_EXTRACTOR_MODEL is set"). The ONTOBRAIN_EXTRACTOR_MODEL override of base R5 stays as it is. No other line of extraction.py changes.

AR2. Probe pin. In tests/live_s5_check.py, PINNED equals the same value as DEFAULT_MODEL in AR1. The probe body and the answer model check use PINNED.

AR3. Probe User-Agent. Every gateway request from tests/live_s5_check.py carries the header User-Agent: onto-brain/1. This is the same value as USER_AGENT in src/onto_brain/extraction.py.

AR4. Protected file exception. At this base ref, AR2 and AR3 already hold in tests/live_s5_check.py, so the builder leaves that file byte identical to the base ref. The order authorizes edits to tests/live_s5_check.py only if AR2 or AR3 fails at the base ref, and then only to the PINNED value and the User-Agent header. Every other file under tests/ that exists at the base ref is protected: it must not be created over, modified or deleted. Those files are fake_extractor.py, ob_helpers.py, stub_gateway.py, test_curation.py, test_extraction.py, test_extraction_user_agent.py, test_layout.py, test_ontology.py, test_queries.py, test_s5_harness.py, test_seed.py, test_server.py, test_spec_supplement.py and test_store.py (14 files, plus live_s5_check.py, which makes 15). The protected base ref named in base R8 is commit 3124c81 for this order.

AR5. Offline suite green. python3 -m unittest discover -s tests -v, run from the repository root with CF_AIG_TOKEN, ONTOBRAIN_GATEWAY_BASE, ANTHROPIC_BASE_URL and ONTOBRAIN_EXTRACTOR_MODEL unset and no network, ends with a summary line that starts with "Ran" and a result of OK. The test count is not lower than the 90 tests at the base ref.

AR6. Live S5 honesty. The live check runs with the pinned model only. The builder runs it as stated in amended S5. If the pinned model does not answer 200, the builder does not substitute another model, retry with another model, or set ONTOBRAIN_EXTRACTOR_MODEL. Reporting S5 as passed without the live call fails this spec. NOT RUN with real probe evidence is an acceptable outcome.

AR7. Builder report. runs/wo-gh-2/builder.output.md carries:
- exactly one line for scenario S5 that contains "S5" and either "RUN" or "NOT RUN";
- the offline suite summary line copied verbatim (the unittest line that starts with "Ran" and states the test count), plus the result line (OK or FAILED with counts);
- for S5: the probe HTTP status, the pinned model id @cf/meta/llama-3.2-3b-instruct, and either the raw extraction with each extracted triple's outcome and reason, or the words NOT RUN with the first 300 characters of the probe body;
- the literal strings "S5" and "tests" (work order required_literals).

AR8. Secret. The CF_AIG_TOKEN value appears in no stdout, stderr, file under the repository, run record or report.

## Scenarios

S5 (amended). Free text contribution through the live extractor. Proves base R5 live path, AR2, AR3, AR6. Run as python3 tests/live_s5_check.py, which the offline suite does not discover, with ONTOBRAIN_EXTRACTOR_MODEL unset.
- a. Preflight: POST {base}/workers-ai/v1/chat/completions with the header cf-aig-authorization: Bearer <CF_AIG_TOKEN>, the header User-Agent: onto-brain/1 and the body {"model": "@cf/meta/llama-3.2-3b-instruct", "messages": [{"role": "user", "content": "Reply with the word ok."}], "max_tokens": 8}. The check records the HTTP status and prints "pinned model: @cf/meta/llama-3.2-3b-instruct".
- b. If the preflight answers 200, the check starts the R4 server on an ephemeral 127.0.0.1 port against a fresh temp store, seeded at startup per R4, using WorkersAIExtractor. It then POSTs /contribute/text with contributor live-s5 and the text "Lena Ortiz is a member of the Data Platform team and works on Project Kestrel.". The expected triples are Lena Ortiz member_of Data Platform and Lena Ortiz works_on Project Kestrel. Next it POSTs /contribute/text with the text "Project Kestrel reports to Lena Ortiz.". The expected result is a reports_to with a Project subject, which R3 quarantines as RELATION_NOT_ALLOWED when the subject is typed Project, or as TYPE_MISMATCH when it is typed Person while Project Kestrel is stored as Project. For each answer the check records the answer model id, which must equal @cf/meta/llama-3.2-3b-instruct, the raw extraction, the expected triples next to the extracted triples, and the outcome and reason of each extracted triple. S5 is then RUN. Whether the model extracted the expected triples is reported as observed, not adjusted.
- c. If the preflight does not answer 200, or if CF_AIG_TOKEN or the base is absent, the check prints NOT RUN with the status (or the missing variable name) and the first 300 characters of the response body. S5 is then reported NOT RUN.
- d. In every case the token value appears in no output, file or record. If the answer model differs from the pinned model, the check exits 1 and the run is invalid. A run with no other model id in any request body proves no substitution; test_S5d_extractor_model_override_is_never_substituted checks this offline.

S7 b (amended). Proves AR1. WorkersAIExtractor against the local stub, with ONTOBRAIN_EXTRACTOR_MODEL unset, sends a request whose body names model "@cf/meta/llama-3.2-3b-instruct" and returns a result whose model is the same id. With ONTOBRAIN_EXTRACTOR_MODEL=@cf/test/model the request names @cf/test/model instead. Evidence: test_extraction.S7WorkersAIRequestTest.test_S7b_request_shape_route_auth_model_and_prompt and tests/test_layout.py (stub request model assertion) pass.

AS1. Proves AR1. Given the built tree, when grep -n '^DEFAULT_MODEL' src/onto_brain/extraction.py runs, then it prints exactly one line, DEFAULT_MODEL = "@cf/meta/llama-3.2-3b-instruct". When git diff 3124c81 -- src/onto_brain/extraction.py runs, then it shows exactly one removed line and one added line, both the DEFAULT_MODEL assignment.

AS2. Proves AR2, AR3, AR4. When git diff --stat 3124c81 -- tests/ runs on the built tree, then it lists no file that exists at the base ref. When grep runs on tests/live_s5_check.py, then it finds PINNED = "@cf/meta/llama-3.2-3b-instruct" and req.add_header("User-Agent", USER_AGENT) with USER_AGENT = "onto-brain/1". test_s5_harness.S5HarnessRunTest.test_S5b_probe_200_runs_with_pinned_model_and_reports_per_triple_outcomes passes, which checks the probe body model against the stub.

AS3. Proves AR5. With no network and the four variables of AR5 unset, python3 -m unittest discover -s tests -v ends with "Ran N tests" with N at least 90, followed by "OK". The five tests named in Evidence now pass: test_S7b_request_shape_route_auth_model_and_prompt, test_S8e_token_absent_from_store_and_result_after_success, test_S5b_probe_200_runs_with_pinned_model_and_reports_per_triple_outcomes, test_S5d_extractor_model_override_is_never_substituted and test_S5d_token_echoed_by_model_never_reaches_output.

AS4. Proves AR6. Unhappy path: given the live gateway answers the preflight with 410 or 403, when the builder runs python3 tests/live_s5_check.py, then the output contains NOT RUN and the status. The builder report marks S5 NOT RUN, quotes the body excerpt, and shows no second live run with a different model id or a set ONTOBRAIN_EXTRACTOR_MODEL. Happy path: given a 200 preflight, the report marks S5 RUN and shows "answer model: @cf/meta/llama-3.2-3b-instruct" for both texts. Evidence: the live check stdout quoted in runs/wo-gh-2/builder.output.md.

AS5. Proves AR7. A check of runs/wo-gh-2/builder.output.md finds one line that matches S5 together with RUN or NOT RUN, a line that starts with "Ran " and contains "tests", the string @cf/meta/llama-3.2-3b-instruct, a probe HTTP status as a 3 digit number or a missing variable name, and either per triple outcomes (accepted, duplicate or quarantined, with a reason code) or NOT RUN with a body excerpt.

AS6. Proves AR8 and the dash guardrail. With the token value in a shell variable, grep -rF "$CF_AIG_TOKEN" over the repository working tree and runs/wo-gh-2/ finds no match, and the live check stdout contains no match. A search for U+2014 and U+2013 in every file the run produces or changes finds none. test_S5d_token_echoed_by_model_never_reaches_output passes offline.

## Guardrails

Standard library only, in source and in tests. The offline suite runs with no network and no CF_AIG_TOKEN, using the fake extractor and the local stub. The only external network call is the S5 live check. No em dash or en dash characters in any produced file. This order merges nothing and deploys nothing; the result stops at the human gate. Base requirements R1 to R8 (except the R5 model id and the R8 base ref, amended above), scenarios S1 to S4, S6, S7 a and S7 c onward, and S8 do not change.

## Out of scope

- Any change to extraction behaviour other than the DEFAULT_MODEL value: prompt, timeout, route, headers, parsing, error codes.
- Choosing, probing or comparing other models. Updating the other six verified candidates in issue 2.
- Any edit to the base spec file .openspec/specs/onto-brain/spec.md. This amendment supersedes its R5 model id and its S5, S7 b and report clauses for this order.
- README, data/, server, store, curation, queries, ontology and seed modules.
- New offline tests. None are needed, because the base ref tests already assert the new pin.
- Merging, deploying, editing workflows or anvil configuration.

## Allowed write set

- src/onto_brain/extraction.py: the DEFAULT_MODEL line only.
- tests/live_s5_check.py: no change expected (AR4). Only if AR2 or AR3 fails at the base ref, the PINNED value and the User-Agent header only.
- runs/wo-gh-2/: run outputs, including builder.output.md.
- brain/worklog.md: run bookkeeping.
- .openspec/specs/onto-brain-s5-repin/spec.md: this spec (spec writer station only).

Everything else is read only for this order, including every other file under tests/, work_orders/, .github/ and anvil.json.

## Open items for the owner

- The intake rewrite of work_orders/wo-gh-2.json in the run working tree dropped the pinned_model field (it holds "@cf/meta/llama-3.2-3b-instruct" at the base ref 3124c81). This spec binds the pin to the base ref value. The owner should restore the field in the order record so that later stations reading the working tree copy do not see it as null.
