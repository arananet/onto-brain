I added 6 tests in one new file, `tests/test_s5_harness.py`. They cover the parts of S5 that the existing suite didn't test. The project check now gives `Ran 89 tests in 19.494s` / `OK`, up from 83 before, and it also passes with an empty environment.

**Starting point:** the implementation and 13 protected test files were already in the base ref (4ebe606), and all 83 tests passed. The spec change in this run only updated the base-ref wording, so the job was to find coverage gaps rather than write tests ahead of a build.

**Gap filled:** for S5, only two of the "NOT RUN" cases of `tests/live_s5_check.py` were tested (missing token, probe returns 401). The new tests run the real script against the local stub gateway on 127.0.0.1, so no external network or real token is needed. They check:
- **S5b, the RUN case:** a probe with the exact spec body; three calls, all to the pinned model with the right route and auth header; the pinned model reported; the raw extraction printed; each triple's outcome, including RELATION_NOT_ALLOWED for the `reports_to` with a Project subject.
- **S5d, no substitution:** with `ONTOBRAIN_EXTRACTOR_MODEL` set to another model, every request still names the pinned model.
- **S5d, token never leaks:** when the model echoes the token back, it appears in neither the output nor the store.
- **S5c, the other NOT RUN cases:** missing gateway base (the variable is named in the message), the probe connection dropping, and a probe returning 500. After a failed probe, no further calls are made.

**Can the tests fail?** They can't fail "before the build" because the build already exists. Instead I made five deliberate defects in throwaway copies of the repo, and each one made the intended test fail: model substitution, the token not being removed, the RELATION_NOT_ALLOWED check skipped, the probe naming another model, and the script carrying on after a failed probe.

**Scenario map:**

| Scenario | Tests |
|---|---|
| S1–S4, S6–S8 | Already covered by the protected tests (named S1a…S8e); nothing added |
| S5 | 2 existing tests in `test_layout.py`, plus the 6 new ones |

**Not covered:**
- The live S5 call itself. The spec makes it a separate live check that the builder reports, and I made no live call.
- The 30-second extractor timeout, because testing it would add a 30-second wait to the suite.

No protected test file was changed (`git diff HEAD -- tests` is clean), and neither file I wrote contains an em or en dash. The full handoff, with the mutation table, is in `runs/wo-gh-1/test-writer.output.md`.