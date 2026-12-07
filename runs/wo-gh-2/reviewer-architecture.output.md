I wrote the review to `runs/wo-gh-2/reviewer-architecture.review.json` with verdict `changes_requested`. The file parses as valid JSON.

- **Fit with the structure:** the source change is one line, `DEFAULT_MODEL` in `src/onto_brain/extraction.py`. The ontology path is untouched and there are no new dependencies.
- **`pinned_model` missing from the work order:** `work_orders/wo-gh-2.json` in the working tree no longer has `pinned_model`, and it gained an `intake_outcome` block. The work order and the report both rely on that field. The builder flagged this and it is still unresolved, so it needs restoring or an explicit owner decision.
- **No decision record:** `brain/decisions` doesn't exist and the worklog wasn't updated. The re-pin amends the model pin and scenario S5, so a short record is needed with the trade-off: the 3B model gives lower extraction quality.
- **Duplicated constants (nit):** `USER_AGENT` and the model pin each appear in both the extractor and the live check, with no offline guard against drift. The work order requires this, so it isn't blocking.
- **No offline test for the probe User-Agent:** the spec forbids new tests, and the live probe returning 200 covers it. Not blocking.

The live run supports the design. The model swapped subject and object on one text, and the ontology path quarantined it as `RELATION_NOT_ALLOWED`.
{"model": "claude-sonnet-5-5"}
