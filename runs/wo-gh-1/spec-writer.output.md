I revised the spec in place at `.openspec/specs/onto-brain/spec.md`. It now uses only ASCII, with no em or en dashes. I changed no other file.

**Requirements changed (R1 to R8):**
- **R1:** the relation set is now a table, and loading fails closed on bad JSON as well as on an undeclared type.
- **R2:** fixes the field names, the timestamp format (`2026-11-10T09:30:00Z`), the atomic write through a temp file and `os.replace`, and memory ids with no gaps.
- **R3:** the validation steps are numbered, and duplicates are checked before functional conflicts. It defines the result object (with `refers_to` on duplicates and conflicts) and the "effective type". A new entity with no type is quarantined as `UNKNOWN_ENTITY_TYPE`.
- **R4:** an endpoint table plus error codes and statuses: `MALFORMED_BODY`, `MISSING_FIELD` and `MISSING_PARAMETER` are 400s; `ENTITY_NOT_FOUND` and `NOT_FOUND` are 404s. Port 8765 comes from the README.
- **R5:** the extractor's route, auth header, prompt contents, 30 second timeout and error codes are now stated, along with how a text record links to its candidate triples.
- **R6:** answer shapes, ordering by memory id, a fixed rule for which neighbour the path search visits first, and an explicit "no path" answer.
- **R7:** the seed counts and coverage rules are now firm numbers.
- **R8:** module and test file names, and the exact commands.

**Scenarios:**
- **S1 to S6** are rewritten with concrete values and lettered cases, and each names the requirements it proves.
- **S7** is new and covers extraction offline, using the fake extractor and a local stub server.
- **S8** is new and covers layout, standard library only, no dashes, and no token leaking.

The spec also adds sections for the builder report contract (scenario table S1 to S8, the verbatim `Ran` line, S5 probe evidence), out of scope, and the allowed write set. There is no `tests/` at the base ref, so the rule against touching existing tests changes nothing in practice.

**Decisions for the owner:**
1. **Gateway URL when the override is unset.** The order gives no default gateway URL. I made it follow the convention in `tools/codex_station.py`: take `ANTHROPIC_BASE_URL`, replace its trailing `/anthropic` with `/workers-ai`, call `/v1/chat/completions`, and send the token in the `cf-aig-authorization` header. Please confirm.
2. **Two new outcome values for free text.** I added `extracted` and `extraction_failed` as outcomes for text memory records, and each extracted candidate gets its own triple record with `source_memory_id`. The spec's original four outcomes don't cover a text record.
3. **What counts as S5 RUN.** It means the preflight returned 200 and the live call was made, with the model's results reported as observed. It does not require the model to extract the expected triples.
4. **Firm numbers I chose.** The seed is 8 to 12 entities and 10 to 14 facts (the order said "about 10" and "about 12"). The extractor timeout is 30 seconds, and probe excerpts are 300 characters.
5. **S7 and S8 are additions.** The report table now has eight lines instead of the six the order names, so that R5 offline and R8 are covered even when S5 is NOT RUN.
6. **Seed on first start.** The server seeds the store when it starts and the store file doesn't exist. That comes from the README, not the order.

This needs approval from another station before the build starts.
{"model": "claude-opus-5-5"}
