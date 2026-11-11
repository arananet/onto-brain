I didn't need to change any code. OntoBrain v1 was already built when this run started, at the base commit `0a55e11`. After checking `src/onto_brain/` against requirements R1 to R8 one clause at a time, I found nothing missing, so the only file I wrote is the builder report at `runs/wo-gh-1/builder.output.md`.

**Results on the final tree:**
- **Offline tests:** `PYTHONPATH=src:. python3 -m unittest discover -s tests` gives `Ran 83 tests in 16.562s` / `OK`. It also passes with no environment variables using the spec's `-v` command. No tests were edited, skipped or deleted, and the protected test files are unchanged.
- **Running the server by hand:** I started it on a temporary store and hit it with curl. It seeded 13 facts, accepted a new one as M-0014, blocked a second `reports_to` as a conflict pointing at M-0003, and returned 400 for a malformed body. Paths, no-path answers, "entity not found" (404) and the quarantine list all behaved as the spec says.
- **S5 (live extraction): NOT RUN.** `CF_AIG_TOKEN` isn't set here, so the live check sent no request. Its output was: probe HTTP status none, pinned model `@cf/meta/llama-3.1-8b-instruct`, probe body "(no request sent)". No other model was tried.
- **Scenarios:** S1, S2, S3, S4, S6, S7 and S8 are marked RUN in the report's table; S5 is NOT RUN. The report contains all 7 required strings and no em or en dashes.

**Still open:**
- S5 needs a live run: set `CF_AIG_TOKEN` and run `python3 tests/live_s5_check.py`.
- I flagged two small differences from the spec for the reviewer. Responses add `; charset=utf-8` to `application/json`. And there is a fallback `500 INTERNAL_ERROR` code the spec doesn't list; it exists so a Python traceback can never reach a client, and none of the scenarios trigger it.

The Quality Charter's visual check doesn't apply because this order has no visual output, so I wrote no comparison file.