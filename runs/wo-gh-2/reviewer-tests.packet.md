# Task packet: reviewer-tests

## Station prompt

# Reviewer Tests

## Role
Check that tests are real, mapped, and passing.

## Inputs
- spec
- tests

## Outputs
- review

## Rules
- Work only from the inputs listed above and the work order in the packet.
- Produce the output as a file in the repo, not as chat text.
- If the inputs are not enough, say what is missing instead of guessing.
- Never approve your own work. Approval belongs to a different station.
- Keep the change small and mapped to a spec scenario where one applies.

## Output Format

Return a JSON object with this structure:

{
  "station": "reviewer-tests",
  "verdict": "pass | fail | changes_requested",
  "findings": [
    "Specific finding with reference to design system rule or quality bar",
    "Another finding if applicable"
  ]
}

The station field must equal "reviewer-tests", the verdict must be one of pass, fail, or changes_requested, and findings must be a list of strings.

## Consumption discipline

Read the spec and the relevant upstream artifacts first. Search before opening files; read only the relevant ranges. Bound command output and summarize long test logs with failures and a path to the full log. Run focused checks while editing and the required project checks at handoff. Reuse valid upstream work. Keep the final handoff concise, with changed files, evidence and unresolved issues. Preserve the required output contract.


## Craft skills

Curated craft guidance resolved for this station and this work order. Order of authority: the work order and its spec, then the project design system and decisions, then promoted practices, then these skills. Where a skill conflicts with any of those, the skill yields. Apply what fits the work in front of you; a skill is a bar to meet, not a checklist to recite.

### Skill: test-design

A test is evidence only if it would fail when the behaviour is wrong. A suite that passes against an empty implementation, or that never touches the real artifact, is a facade and is worse than no suite because it is trusted.

**Map to the spec**
- One spec scenario, at least one test, named after the scenario it proves (S3 in the test name or docstring). A reader should be able to go from a scenario id to its test and back.
- Test the behaviour the scenario states, through the public interface. Do not assert private structure, call order or exact log text unless the spec requires it.

**Make the test able to fail**
- Before the implementation exists the new tests must fail, and fail for the right reason (the behaviour is missing, not an import error). Run them and record that.
- Exercise the real thing: read the real file the order produces, call the real function, run the real command. A test that builds its own copy of the expected output and checks the copy proves nothing.
- Assert specific values. `assertTrue(result)` and "does not raise" are rarely enough; state the expected value, count or message.
- Do not mock the unit under test, and do not mock so much that the test only checks the mocks. Fake the edges (network, clock, randomness), keep the logic real.

**Cover what breaks**
- For each scenario ask: empty, one, many; the boundary and one past it; malformed input; missing file or dependency; repeated call; wrong type. Write the cases that could plausibly fail.
- For every validation rule, test one input that passes and one that is rejected with the named reason.
- For anything computed from the tree (counts, lists, versions), compute the expected value in the test at run time instead of hard coding a number that will go stale.

**Keep tests trustworthy**
- Deterministic: no dependence on wall clock, test order, network or leftover files. Use temporary directories and fixed seeds.
- Isolated: each test sets up what it needs and cleans up. No test depends on another having run.
- Fast and readable: arrange, act, assert, with one clear reason to fail per test. Use helpers for setup so the body shows only what matters.
- Follow the project's existing test framework, layout and naming. Do not add a test dependency the project does not already use.

**Account for the suite honestly**
- State the baseline count before your change, the tests you added and the tests you edited, and why each edit was needed.
- Never weaken, skip or delete an existing test to make a run pass. If an existing test is wrong, say so and name it; that is a finding, not a cleanup.
- Reported results must reproduce against the final tree. Run the full project check command last and quote its real summary line.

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

- intake: executed
- spec-writer: executed
- test-writer: executed
- builder: executed
- checks-gate: passed
- reviewer-spec: executed
- reviewer-security: executed

## Run context

Read the upstream work before you start; it is the input your station builds on.
The checks gate runs the project checks listed here; run them yourself before you hand off.

- Spec for this order: .openspec/specs/onto-brain-s5-repin/spec.md
- Output of intake: runs/wo-gh-2/intake.output.md
- Output of spec-writer: runs/wo-gh-2/spec-writer.output.md
- Output of test-writer: runs/wo-gh-2/test-writer.output.md
- Output of builder: runs/wo-gh-2/builder.output.md
- Output of reviewer-spec: runs/wo-gh-2/reviewer-spec.output.md
- Output of reviewer-security: runs/wo-gh-2/reviewer-security.output.md
- Project check: `PYTHONPATH=src:. python3 -m unittest discover -s tests`

## Output contract

Your complete answer is exactly one review JSON object written to runs/wo-gh-2/reviewer-tests.review.json. The free output transcript stays as provenance and is never parsed for a review.
