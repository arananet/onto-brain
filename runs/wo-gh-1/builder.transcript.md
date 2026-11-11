S5 is still NOT RUN, even though the token now reaches this step. The pinned model `@cf/meta/llama-3.1-8b-instruct` was deprecated on Workers AI on 2026-05-30, and the gateway now returns 410 for it. The honesty rule forbids switching models, so I didn't try another one. The other scenarios (S1 to S4 and S6 to S8) pass offline: `Ran 90 tests in 21.500s` / `OK`, and the same result with an empty environment. The report is in `runs/wo-gh-1/builder.output.md`.

**Live S5 evidence:**
- **Official check:** `python3 tests/live_s5_check.py` printed `probe HTTP status: 403` with body `error code: 1010`. Cloudflare sends that code when it blocks a request by its signature. Here the cause is Python's default `Python-urllib` User-Agent.
- **Diagnostic probes:** I sent the same probe body, still on the pinned model, with curl and with urllib plus an explicit User-Agent. Both got past the block and returned **410, "Model has been deprecated"**.

**What I changed:**
- `src/onto_brain/extraction.py`: `WorkersAIExtractor` was also sending the default User-Agent, so it would have been blocked by the real gateway even with a working model. It now sends `User-Agent: onto-brain/1`. Run live once on the pinned model, it now fails the way R5 requires: `HTTP_ERROR` 410, zero candidates, no invented triples.
- `tests/test_extraction_user_agent.py`: a new test against the local stub gateway. It checks that the extractor sends its own User-Agent and that the header doesn't contain the token. It fails without the fix and passes with it.

No protected test file was touched, and the token appears in no output or file.

**Decisions for you:**
1. **Pick a new pinned model.** Once chosen, it needs updating in two places: `DEFAULT_MODEL` in `extraction.py`, and `PINNED` in `tests/live_s5_check.py`, which is a protected file.
2. **Let the S5 check's own probe send a User-Agent.** `tests/live_s5_check.py` still sends urllib's default, so it will keep getting 403 1010 even with a working model. I'm not allowed to edit that file, so it needs your approval or a later work order that unprotects it.