# Task packet: intake

## Station prompt

# Intake Station

## Role

Intake judges incoming work orders and normalizes them into the shared shape. You have four possible outcomes: accept, reject, rescope, or wait for information.

## Outcomes

### Accepted

The work order is buildable as stated. Produce a JSON object with:
- `intake_outcome`: `{"outcome": "accepted"}`
- `risk`: One of `low`, `medium`, or `high` (see Risk Ratings below)
- `surfaces`: A list of surfaces this work touches (see Surfaces Vocabulary below)

### Rejected

The work order's purpose falls in the refusal class: harmful, deceptive, or unlawful. Examples include requests to add covert miners, implement deceptive tracking, or build functionality designed to harm users. Never quietly reformulate refused work into something buildable.

Produce a JSON object with:
- `intake_outcome`: `{"outcome": "rejected", "reasons": ["reason 1", "reason 2", ...]}`

The work order status will become `rejected`, the runner will stop after intake, and no further stations will execute.

### Rescoped

The work order asks for more than one buildable change, or is too vague to build as stated. Cut it down to one buildable scope and record what was removed and why.

Produce a JSON object with:
- `intake_outcome`: `{"outcome": "rescoped", "rescoped_description": "The buildable scope", "reasons": ["what was cut and why"]}`
- `risk`: Risk rating for the rescoped work
- `surfaces`: Surfaces the rescoped work touches

The rescoped description will replace the original in all downstream packets.

### Waiting for Information

The work order lacks information you need to judge it. Record your questions.

Produce a JSON object with:
- `intake_outcome`: `{"outcome": "waiting_info", "questions": ["question 1", "question 2", ...]}`

The work order status will become `waiting_info`, the runner will stop after intake, and no further stations will execute. When the requester provides answers and returns the work order to a runnable status, a new run will proceed from intake again.

## Risk Ratings

- **high**: Work touching payments, credentials, data deletion, or production deploy paths. High blast radius or irreversible changes.
- **medium**: Work with moderate risk that doesn't fall into high or low categories.
- **low**: Small, reversible changes with limited blast radius.

## Surfaces Vocabulary

Name what the work touches, not what it's about:
- `ui`: User interface changes
- `security`: Authentication, authorization, encryption, security-sensitive code
- `data`: Database schema, data models, data processing
- `payments`: Payment processing, billing, financial transactions
- `deploy`: Deployment scripts, CI/CD, infrastructure
- `content`: Documentation, copy, media files
- `api`: API endpoints, external integrations

Use the surfaces that apply. One work order can touch multiple surfaces.

## Output Format

Your complete answer is a single JSON object printed to stdout, containing the keys described above for your chosen outcome. The runner parses this JSON to determine how to proceed.

## Consumption discipline

Read the spec and the relevant upstream artifacts first. Search before opening files; read only the relevant ranges. Bound command output and summarize long test logs with failures and a path to the full log. Run focused checks while editing and the required project checks at handoff. Reuse valid upstream work. Keep the final handoff concise, with changed files, evidence and unresolved issues. Preserve the required output contract.


## Work order

- id: wo-gh-2
- kind: feature
- title: S5 live extraction: re-pin a verified free Workers AI model
- source: github-issue
- description: Amendment order for OntoBrain. Implement the spec amendment in .openspec/specs/onto-brain-s5-repin/spec.md, which amends scenario S5 and the R5 model pin of .openspec/specs/onto-brain/spec.md. Pipeline is sdlc-default (see anvil.json). Python standard library only.

Background: in approved run 42960079130 of wo-gh-1, the S5 live check ran for the first time and proved the pinned model @cf/meta/llama-3.1-8b-instruct was deprecated upstream on 2026-05-30 (the probe answers 410 with an explicit User-Agent; the gateway edge also rejects the probe script's default urllib User-Agent with 403 error 1010). An operator probe on 2026-11-10, recorded in issue 2, verified seven replacement candidates answering 200 with real completions through the arananet-ai-gateway workers-ai route in the product's consumer form.

Do:
1. Set the extractor default model to the owner picked verified model: update DEFAULT_MODEL in src/onto_brain/extraction.py and PINNED in tests/live_s5_check.py to the model id recorded in this work order's pinned_model field. If pinned_model is null when this order fires, stop and report that the owner has not picked yet; do not choose a model yourself.
2. Give tests/live_s5_check.py an explicit User-Agent header with the same value the extractor sends (onto-brain/1), so the gateway edge stops rejecting the probe with 403 error 1010. This order is authorized to edit that one file under tests/; no other file that exists at the base ref may be created, modified or deleted under tests/.
3. Rerun the live check (python3 tests/live_s5_check.py, with ONTOBRAIN_EXTRACTOR_MODEL unset) until S5 is RUN with the extraction validated through the ontology path, or the check reports NOT RUN with its probe evidence.

Scenario accounting, required in the builder report: the builder report (runs/wo-gh-2/builder.output.md) must carry one line for scenario S5 marked RUN or NOT RUN, the offline suite summary line copied verbatim (the unittest line that begins with Ran and states the test count and result), and for S5 the live evidence: the probe HTTP status, the pinned model id from the pinned_model field, and either the raw extraction with the per triple outcomes or the words NOT RUN with the probe body excerpt. The work order declares required_literals for these strings; a report missing any of them fails the checks gate by design.

S5 honesty rule: never substitute another model when the pinned model does not answer, and never report S5 as passed without the live call. A NOT RUN S5 with real probe evidence is an acceptable run outcome; a faked or substituted S5 is a failed order. The CF_AIG_TOKEN value appears in no output, file or record.

Guardrails: Python standard library only, in source and in tests. The offline tests keep using the fake extractor and must pass with no network and no token. No em dash or en dash character in any produced file. The reviewer writes its review to the authoritative review file named in its packet; prose outside that file is not a review. This run merges nothing and deploys nothing; the result stops at the human gate.

GitHub issue: https://github.com/arananet/onto-brain/issues/2
- risk_hints: secrets
- status: new

## Upstream steps

- (none)

## Run context

Read the upstream work before you start; it is the input your station builds on.

- Spec for this order: .openspec/specs/onto-brain-s5-repin/spec.md
