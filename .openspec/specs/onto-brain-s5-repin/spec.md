# OntoBrain amendment: S5 live extraction re-pin

Amends: .openspec/specs/onto-brain/spec.md (the R5 default model pin and scenario S5)
Work order: wo-gh-2
Source issue: https://github.com/arananet/onto-brain/issues/2
Status: staged. This amendment is filed, not fired: no run branch exists and no run has been launched under it.

## Purpose

Scenario S5 (free text contribution through the live extractor) is the one scenario of the OntoBrain spec that has never run. Run 42960079130 of wo-gh-1 proved why: the pinned candidate model was retired upstream before it was ever probed successfully, and the probe script itself is rejected by the gateway edge for its default User-Agent. This amendment re-pins S5 to a live verified free model and repairs the probe, without changing any other requirement of the base spec.

## Evidence

- Deprecation: with an explicit User-Agent, the probe of @cf/meta/llama-3.1-8b-instruct answers 410, body "Model has been deprecated: @cf/meta/llama-3.1-8b-instruct was deprecated on 2026-05-30" (AiError, internalCode 5028), recorded in the wo-gh-1 run evidence.
- Probe rejection: without an explicit User-Agent, the gateway edge answers 403, error code 1010, for urllib's default agent. The product extractor already sends the header User-Agent: onto-brain/1 since wo-gh-1; the protected probe script tests/live_s5_check.py does not.
- Replacement probe (2026-11-10, issue 2): seven models from the account catalog answer 200 with real completions through the arananet-ai-gateway workers-ai route in the product's consumer form. The verified set and the full probe table live in issue 2.

## What changes

1. R5 pin: DEFAULT_MODEL in src/onto_brain/extraction.py changes from @cf/meta/llama-3.1-8b-instruct to the model id recorded in work_orders/wo-gh-2.json, field pinned_model. The owner picks pinned_model from the verified set in issue 2 before this order fires; a null pinned_model at fire time means the order must not run.
2. Probe pin: PINNED in tests/live_s5_check.py changes to the same pinned_model value.
3. Probe agent: tests/live_s5_check.py sends an explicit User-Agent header with the value onto-brain/1 on its gateway requests, matching the extractor.
4. Protected file exception: the base spec protects every file under tests/ that exists at the base ref. This amendment authorizes editing exactly one of them, tests/live_s5_check.py, and only for changes 2 and 3. Every other protected file rule of the base spec stands.

Nothing else in the base spec changes: requirements R1 to R8, scenarios S1 to S4 and S6 to S8, the guardrails and the offline suite are untouched.

## Amended scenario S5

S5: free text contribution through the live extractor. Proves the R5 live path. Run as python3 tests/live_s5_check.py (not discovered by the offline suite because its name does not start with test_), with ONTOBRAIN_EXTRACTOR_MODEL unset.

- a. Preflight: the check calls the workers-ai route of the arananet-ai-gateway with the pinned model and a minimal prompt, sending the explicit User-Agent from change 3 and the CF_AIG_TOKEN from the environment.
- b. If the preflight answers 200: start the R4 server on an ephemeral 127.0.0.1 port against a fresh temp store (seeded at startup per R4) using WorkersAIExtractor, POST /contribute/text with contributor live-s5 and the text "Lena Ortiz is a member of the Data Platform team and works on Project Kestrel." (expected triples: Lena Ortiz member_of Data Platform; Lena Ortiz works_on Project Kestrel), then POST /contribute/text with "Project Kestrel reports to Lena Ortiz." (expected: a reports_to with a Project subject, which R3 quarantines as RELATION_NOT_ALLOWED when typed Project, or as TYPE_MISMATCH when typed Person while Project Kestrel is stored as Project). Record the model id from the answer (it must equal pinned_model), the raw extraction, the expected triples next to the extracted triples, and the outcome and reason of each extracted triple. S5 is RUN. Whether the model extracted the expected triples is reported as observed, not adjusted.
- c. If the preflight does not answer 200, or CF_AIG_TOKEN or the base is absent: the check prints NOT RUN with the status (or the missing variable name) and the first 300 characters of the response body, and S5 is reported NOT RUN.
- d. In every case the token value appears in no output, file or record. Substituting another model, retrying with another model, or reporting S5 as passed without the live call fails this spec.

## Builder report contract

The builder report (runs/wo-gh-2/builder.output.md) carries:

- one line for scenario S5 marked RUN or NOT RUN;
- the offline suite summary line copied verbatim (the unittest line that begins with Ran and states the test count and result);
- for S5: the probe HTTP status, the pinned model id (the pinned_model value), and either the raw extraction with the per triple outcomes, or the words NOT RUN with the probe body excerpt.

## Guardrails

Standard library only. The offline suite must stay green and runs with no network and no CF_AIG_TOKEN. The only external network call is the S5 live check. The CF_AIG_TOKEN value is never printed, logged, stored, returned in an answer or committed. No em dash or en dash characters in any produced file. This order merges nothing and deploys nothing; the result stops at the human gate.

## Allowed write set

- src/onto_brain/extraction.py (the DEFAULT_MODEL value only)
- tests/live_s5_check.py (the PINNED value and the User-Agent header only, per the exception above)
- runs/wo-gh-2/ (run outputs)
- brain/worklog.md (run bookkeeping)
