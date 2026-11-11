I kept the expanded spec at `.openspec/specs/onto-brain/spec.md` and fixed four small problems in it; it is otherwise unchanged. I checked the work order line by line against it, and every part of R1 to R8, the guardrails, the rule that S5 is never faked or run on another model, and the builder report contract is covered. My handoff note is at `runs/wo-gh-1/spec-writer.output.md`, and neither file has an em or en dash.

**Scenarios I changed:**
- **S3 d:** now a real example: Omar Diaz, a new person with no type, is added to a seeded team, and the contribution is quarantined with UNKNOWN_ENTITY_TYPE.
- **S5 b:** now says the live check starts the server on a temporary local port, against a fresh store, using the live extractor. I also fixed the expected result for "Project Kestrel reports to Lena Ortiz". It was RELATION_NOT_ALLOWED only, but under the validation order it can also be TYPE_MISMATCH: that happens when the model calls Kestrel a Person while the store already has it as a Project.
- **S8 b:** test files may now import helper modules that live under `tests/`. As written, the required fake extractor and stub server would have failed the standard-library-only check.
- **S8 e:** the "token never leaks" check now has something to test. After each extraction call in S7, the store file and the returned answer are searched for the test token.

R1 to R8 and S1, S2, S4, S6 and S7 are unchanged.

**Decisions for you, carried over from the expanded spec and still open:**
1. **Gateway address:** when `ONTOBRAIN_GATEWAY_BASE` is unset, it is worked out from `ANTHROPIC_BASE_URL`, the same way `tools/codex_station.py` does it. The order gives no default.
2. **Free-text outcomes:** free-text contributions get two new outcomes, `extracted` and `extraction_failed`. Each triple pulled from the text is also recorded on its own, pointing back to the text record.
3. **When S5 counts as RUN:** S5 is RUN when the preflight call returns 200 and the live call is made. Whatever the model extracts is reported as it came back.
4. **Numbers the order didn't fix:** I set the seed at 8 to 12 entities and 10 to 14 facts (the order said "about 10" and "about 12"). The extractor timeout is 30 seconds, and the probe excerpt is 300 characters.
5. **Report table size:** the report table has eight rows, S1 to S8, not the six the order names. S1 to S6 are all still there, so the required strings are met.
6. **Seeding at startup:** the server loads the seed data at startup if the store file is missing. That comes from the README, not the order.

The spec still needs approval from another station before the build starts.