I added 20 tests in one new file, `tests/test_spec_supplement.py`, and the full project check passes: `Ran 83 tests in 18.138s` / `OK`. One part of the definition of done can't be met: the base ref already contains the full implementation, so the new tests can't fail "before the build".

**Baseline:** the base ref already had the code in `src/onto_brain/` and `data/`, plus 12 protected test files covering S1 to S8. Before my change the suite ran 63 tests, all passing. I didn't edit, skip or delete any existing test; `git status` shows only the new file under `tests/`.

**Showing the new tests can fail:** instead, I ran them against throwaway copies of the repo with one deliberate bug in each. The real tree was not changed. Five of six bugs were each caught by the intended test:
- path search ordering by name instead of memory id
- the token left unredacted when the model echoes it
- `ONTOBRAIN_PORT` ignored
- the HTTP status not recorded on a failed extraction
- the reason dropped from a quarantined record

The sixth bug, dropping empty payload values, went unnoticed because no test triple has an empty value. No scenario requires that case.

**Scenario to added tests** (the protected base tests still cover every scenario):

| Scenario | What the new tests add |
|---|---|
| S1 | an unmodified ontology copy loads (control); one bad type among several object types fails, the error names `about` and the type, and no store is created |
| S2 | no temp file after mixed outcomes; payload stored as received; reason present only on quarantined records; 12 parallel POSTs get unique, gapless ids; the server command honours `--store`/`--port` and `ONTOBRAIN_STORE`/`ONTOBRAIN_PORT` and seeds a missing store |
| S3 | a duplicate over HTTP answers 200 with `refers_to`; every missing query parameter gives 400 `MISSING_PARAMETER`; each missing triple field is named; malformed `/contribute/text` bodies give 400; PUT and PATCH give 404 `NOT_FOUND` |
| S4 | over HTTP: the conflict answer refers to the kept fact, `/ask` still returns only that fact, and repeating it is a duplicate |
| S5 | **not covered:** it is a live network check by spec. I didn't make the live call; the existing offline harness tests are unchanged |
| S6 | a tie between equal-length paths is broken by memory id, not name, in both directions; `/path` and `/entity` over HTTP match the library |
| S7 | a gateway 500 appends exactly one text record and stores the status; an extracted fact repeating a seed fact is recorded as a duplicate; a failed extraction over HTTP still answers 200 |
| S8 | the token never appears in the store or the answer, even when the model echoes it or the gateway returns an error |

**Caveats:**
- The current server handles one request at a time, so the S2 parallel test checks the promise (unique, gapless ids) but doesn't stress the store lock.
- The spec says the HTTP status is "recorded" without naming a field, so that test looks for 500 in any field of the text record rather than a fixed key name.

The station report, with the per-test map and the bug-injection results, is in `runs/wo-gh-1/test-writer.output.md`. Approval belongs to another station.