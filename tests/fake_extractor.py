"""Deterministic fake extractor for the offline suite (R5). No network."""

import ob_helpers


class FakeExtractor:
    def __init__(self, candidates, raw_output="[canned raw output]", model="fake/canned-model", extraction_error=None):
        self.candidates = [dict(c) for c in candidates]
        self.raw_output = raw_output
        self.model = model
        self.extraction_error = extraction_error
        self.calls = []

    def __call__(self, text):
        self.calls.append(text)
        extraction = ob_helpers.need("extraction")
        return extraction.ExtractionResult(
            model=self.model,
            raw_output=self.raw_output,
            candidates=[dict(c) for c in self.candidates],
            extraction_error=self.extraction_error,
        )
