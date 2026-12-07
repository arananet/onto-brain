# Builder output: wo-gh-2

S5: RUN (live call made with the pinned model @cf/meta/llama-3.2-3b-instruct, probe HTTP status 200, extraction validated through the ontology path)

## Pinned model source

The working tree copy of work_orders/wo-gh-2.json has no pinned_model field, because the intake rewrite dropped it. At the base ref 3124c81 the field is "@cf/meta/llama-3.2-3b-instruct". work-orders/issue-2.json has the same value, and so does the spec (AR1). The owner has picked, so I used that value. I did not choose a model. I did not restore the field either, because work_orders/ is outside the write set. The owner should restore it (spec open item).

## Change

| File | Change | Serves |
|---|---|---|
| src/onto_brain/extraction.py | `DEFAULT_MODEL = "@cf/meta/llama-3.1-8b-instruct"` changed to `DEFAULT_MODEL = "@cf/meta/llama-3.2-3b-instruct"`. This is the only line changed. | AR1, S7 b (amended), AS1, AS3 |
| tests/live_s5_check.py | Not changed (AR4). At the base ref it already has `PINNED = "@cf/meta/llama-3.2-3b-instruct"`, `USER_AGENT = "onto-brain/1"` and `req.add_header("User-Agent", USER_AGENT)` (line 50). | AR2, AR3, AS2 |
| runs/wo-gh-2/live_s5_check.stdout.txt | Verbatim stdout of the live run. | AS4 evidence |
| runs/wo-gh-2/builder.output.md | This report. | AR7 |

No file under tests/ was created, modified or deleted. `git diff 3124c81 -- tests/` is empty. `git diff 3124c81 -- src/` shows one removed line and one added line, and both are the DEFAULT_MODEL assignment.

## Offline suite (AR5, AS3)

Command: `env -u CF_AIG_TOKEN -u ONTOBRAIN_GATEWAY_BASE -u ANTHROPIC_BASE_URL -u ONTOBRAIN_EXTRACTOR_MODEL PYTHONPATH=src:. python3 -m unittest discover -s tests`

Ran 90 tests in 20.413s

OK

At the base ref the result was "Ran 90 tests" and "FAILED (failures=5)". All five tests the spec names now pass.

## S5 live evidence (AR6, AS4)

Command: `env -u ONTOBRAIN_EXTRACTOR_MODEL PYTHONPATH=src:. python3 tests/live_s5_check.py`. It exited 0 and wrote nothing to stderr. I ran it once, with only the pinned model, and made no run with another model or with ONTOBRAIN_EXTRACTOR_MODEL set. ONTOBRAIN_GATEWAY_BASE was unset, so the script derived the gateway base from ANTHROPIC_BASE_URL, as it is written to do.

- pinned model: @cf/meta/llama-3.2-3b-instruct
- probe HTTP status: 200
- answer model for both texts: @cf/meta/llama-3.2-3b-instruct

Text 1: "Lena Ortiz is a member of the Data Platform team and works on Project Kestrel."

    raw extraction: [
      {"subject": "Lena Ortiz", "relation": "member_of", "object": "Data Platform team", "subject_type": "Person", "object_type": "Team"},
      {"subject": "Lena Ortiz", "relation": "works_on", "object": "Project Kestrel", "subject_type": "Person", "object_type": "Project"}
    ]
    expected triples: [('Lena Ortiz', 'member_of', 'Data Platform'), ('Lena Ortiz', 'works_on', 'Project Kestrel')]
    extracted triples: [('Lena Ortiz', 'member_of', 'Data Platform team'), ('Lena Ortiz', 'works_on', 'Project Kestrel')]
    triple Lena Ortiz (Person) member_of Data Platform team (Team): M-0015 accepted
    triple Lena Ortiz (Person) works_on Project Kestrel (Project): M-0016 accepted

Text 2: "Project Kestrel reports to Lena Ortiz."

    raw extraction: [
      {"subject": "Lena Ortiz", "relation": "reports_to", "object": "Project Kestrel", "subject_type": "Person", "object_type": "Project"}
    ]
    expected triples: [('Project Kestrel', 'reports_to', 'Lena Ortiz')]
    extracted triples: [('Lena Ortiz', 'reports_to', 'Project Kestrel')]
    triple Lena Ortiz (Person) reports_to Project Kestrel (Project): M-0018 quarantined_violation RELATION_NOT_ALLOWED

The last line of the check stdout reports the scenario as run (see runs/wo-gh-2/live_s5_check.stdout.txt).

Observed differences from the expected triples, reported as they came back and not adjusted:
- Text 1: the model named the object "Data Platform team" instead of "Data Platform". It was accepted as a Team entity.
- Text 2: the model swapped subject and object, giving Lena Ortiz reports_to Project Kestrel. The ontology path still quarantined it as RELATION_NOT_ALLOWED, because the object of reports_to is typed Project.

## Secret (AR8, AS6)

`grep -F "$CF_AIG_TOKEN"` found 0 matches in the live stdout and 0 in stderr. `grep -rlF "$CF_AIG_TOKEN" . --exclude-dir=.git` over the working tree, including runs/wo-gh-2/, found no file.

## Open or unverified

- The pinned_model field is still missing from the working tree copy of work_orders/wo-gh-2.json. That fix belongs to the owner and is outside this write set.
- No offline test covers AR3 (the probe User-Agent). The test writer noted this gap, and the spec forbids new tests here. AR3 holds by the grep at line 50 and by the live probe answering 200 rather than 403.
- brain/worklog.md was not updated.
{"model": "claude-opus-5-5"}
