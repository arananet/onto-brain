I've rewritten the spec at `.openspec/specs/onto-brain-s5-repin/spec.md`. The checks I could run were checks against the base ref (3124c81), and they showed that most of what the order asks for is already in place.

**State of the base ref:**
- `tests/live_s5_check.py` already has `PINNED = "@cf/meta/llama-3.2-3b-instruct"` and sends the header `User-Agent: onto-brain/1` (done in the operator commit).
- `tests/test_extraction.py`, `tests/test_layout.py` and `tests/test_s5_harness.py` already expect the new pin.
- `DEFAULT_MODEL` in `src/onto_brain/extraction.py` is still `@cf/meta/llama-3.1-8b-instruct`. Because of that, the offline suite ends with "Ran 90 tests" and "FAILED (failures=5)". The spec names all five failing tests.

So the builder's only code change is the one `DEFAULT_MODEL` line. `tests/live_s5_check.py` should stay byte identical to the base ref.

**Requirement and scenario ids:**
- **New requirements:** AR1 (extractor default pin), AR2 (probe pin), AR3 (probe User-Agent), AR4 (the one-file exception for `tests/live_s5_check.py`, plus the full list of 15 protected files under `tests/` at this base ref), AR5 (offline suite green with at least 90 tests), AR6 (S5 honesty, no other model), AR7 (builder report contract), AR8 (the token never appears anywhere).
- **Amended scenarios:** S5 and S7 b, both now naming `@cf/meta/llama-3.2-3b-instruct`.
- **New scenarios:** AS1 to AS6, each naming the requirement it proves. Each one is checked by a command (`grep` or `git diff`), a named test, or quoted live output.
- **Scope:** the spec states what is out of scope and the allowed write set.

The spec contains no em dash or en dash characters (checked).

**For you to decide:**
- **Missing `pinned_model` field:** the intake step's uncommitted rewrite of `work_orders/wo-gh-2.json` removed the field. At the base ref it is `@cf/meta/llama-3.2-3b-instruct`, and the spec ties the pin to that value. Later stations reading the working-tree copy will see the field as null, so the field should be put back in the order record.
- **Base spec left as is:** the base spec `.openspec/specs/onto-brain/spec.md` still names the old model in R5, S5, S7 b and the report section, and its R8 still points at base ref 4ebe606. This amendment overrides those clauses for this order without editing that file. Whether to fold the change into the base spec later is up to you.
{"model": "claude-opus-5-5"}
