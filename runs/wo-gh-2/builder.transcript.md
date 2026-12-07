I changed the default model to the owner's pick, the offline suite now passes, and the live S5 check ran for real: **S5 RUN**.

**Pinned model source:** the working copy of `work_orders/wo-gh-2.json` no longer has a `pinned_model` field, because the intake step's rewrite dropped it. At the base commit 3124c81 the field is `@cf/meta/llama-3.2-3b-instruct`. `work-orders/issue-2.json` and the spec give the same value, so the owner had picked and I didn't choose a model. I couldn't put the field back because `work_orders/` is outside what this order may edit, so the owner needs to restore it.

**Change:** one line in `src/onto_brain/extraction.py:15`. `DEFAULT_MODEL` is now `"@cf/meta/llama-3.2-3b-instruct"`. `tests/live_s5_check.py` already had the new pin and the `onto-brain/1` User-Agent at the base commit, so it is unchanged, as the spec requires. Nothing under `tests/` was touched.

**Offline suite** (`PYTHONPATH=src:. python3 -m unittest discover -s tests`, run with the token and gateway variables unset): `Ran 90 tests in 20.413s` / `OK`. At the base commit it was 90 tests with 5 failures, all caused by the old model id.

**Live S5:** I ran `python3 tests/live_s5_check.py` once, with `ONTOBRAIN_EXTRACTOR_MODEL` unset and no other model tried.
- The probe answered HTTP 200, and both answers came back from `@cf/meta/llama-3.2-3b-instruct`.
- **First text:** both triples were accepted. The model named the team "Data Platform team" rather than the expected "Data Platform".
- **Second text:** the model swapped subject and object. The ontology checks still quarantined the result with reason `RELATION_NOT_ALLOWED`, as intended.
- I recorded these differences as they came back and didn't adjust them.

**Checks:**
- The token value was not found in the live output or anywhere in the working tree.
- No em or en dashes are in the files I produced.

**Still open:**
- The missing `pinned_model` field above.
- No offline test checks that the probe sends the User-Agent. The test-writer flagged this, and the spec forbids new tests in this order.
- I didn't update `brain/worklog.md`.

Nothing is committed.

Files are in `runs/wo-gh-2/`:
- builder.output.md
- live_s5_check.stdout.txt