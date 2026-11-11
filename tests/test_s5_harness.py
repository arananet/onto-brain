"""S5 harness offline: the live check script tests/live_s5_check.py driven against a local stub.

The protected suite covers the S5 c NOT RUN branches for a missing token and a
non 200 probe. This file covers the rest of the harness contract without any
external network: the S5 b RUN branch (probe 200, server started with
WorkersAIExtractor, two texts posted, pinned model reported, raw extraction and
per triple outcomes printed), the S5 d rule that no other model is ever
substituted, the S5 d rule that the token never appears in output, and the
remaining S5 c NOT RUN branches (missing base, probe call failure).

The stub answers every request with the same canned content, so the second
text gets the same candidates as the first; the assertions account for that.
"""

import json
import os
import subprocess
import sys
import unittest

from ob_helpers import REPO, TESTS_DIR, need
from stub_gateway import StubGateway

PINNED = "@cf/meta/llama-3.1-8b-instruct"
TOKEN = "s5-harness-token-7c3e"
CHECK = TESTS_DIR / "live_s5_check.py"
EXPECTED_PROBE = {"model": PINNED, "messages": [{"role": "user", "content": "Reply with the word ok."}],
                  "max_tokens": 8}

CANNED = [
    {"subject": "Lena Ortiz", "relation": "member_of", "object": "Data Platform",
     "subject_type": "Person", "object_type": "Team"},
    {"subject": "Lena Ortiz", "relation": "works_on", "object": "Project Kestrel",
     "subject_type": "Person", "object_type": "Project"},
    {"subject": "Project Kestrel", "relation": "reports_to", "object": "Lena Ortiz",
     "subject_type": "Project", "object_type": "Person"},
]


def clean_env(**extra):
    e = {k: v for k, v in os.environ.items()
         if k not in ("CF_AIG_TOKEN", "ONTOBRAIN_GATEWAY_BASE", "ANTHROPIC_BASE_URL", "ONTOBRAIN_EXTRACTOR_MODEL")}
    e.update(extra)
    return e


def run_check(environ):
    return subprocess.run([sys.executable, str(CHECK)], cwd=str(REPO), env=environ,
                          capture_output=True, text=True, timeout=120)


def triple_lines(stdout):
    return [line for line in stdout.splitlines() if line.startswith("triple ")]


class S5HarnessRunTest(unittest.TestCase):
    def setUp(self):
        # The RUN branch needs the real library; fail (not error on import) if it is absent.
        need("server")
        need("extraction")

    def test_S5b_probe_200_runs_with_pinned_model_and_reports_per_triple_outcomes(self):
        with StubGateway() as stub:
            stub.mode, stub.content = "ok", json.dumps(CANNED)
            proc = run_check(clean_env(CF_AIG_TOKEN=TOKEN, ONTOBRAIN_GATEWAY_BASE=stub.base))
            requests = list(stub.requests)
        out = proc.stdout
        self.assertEqual(proc.returncode, 0, out + proc.stderr)
        self.assertIn("probe HTTP status: 200", out)
        self.assertIn("pinned model: " + PINNED, out)
        self.assertEqual(out.strip().splitlines()[-1], "S5 RUN")
        self.assertNotIn("INVALID", out)
        self.assertNotIn("NOT RUN", out)

        # One probe plus one extraction call per text, all to the pinned model on the workers-ai route.
        self.assertEqual(len(requests), 3, [r["body"] for r in requests])
        self.assertEqual(requests[0]["body"], EXPECTED_PROBE)
        for r in requests:
            self.assertEqual(r["path"], "/workers-ai/v1/chat/completions")
            self.assertEqual(r["body"]["model"], PINNED)
            self.assertEqual(r["lower_headers"].get("cf-aig-authorization"), "Bearer " + TOKEN)

        # Both texts answered by the pinned model, with the raw extraction printed.
        self.assertEqual(out.count("answer model: " + PINNED), 2)
        self.assertEqual(out.count("extraction_error: None"), 2)
        self.assertEqual(out.count("raw extraction: " + json.dumps(CANNED)), 2)

        # Per triple outcomes through the real R3 path: first text accepts two and quarantines
        # the Project subject reports_to; the second text repeats them as duplicates and quarantine.
        lines = triple_lines(out)
        self.assertEqual(len(lines), 6, lines)
        first, second = lines[:3], lines[3:]
        self.assertIn("member_of Data Platform", first[0])
        self.assertIn("accepted", first[0])
        self.assertIn("works_on Project Kestrel", first[1])
        self.assertIn("accepted", first[1])
        self.assertIn("reports_to Lena Ortiz", first[2])
        self.assertIn("quarantined_violation RELATION_NOT_ALLOWED", first[2])
        self.assertIn("duplicate", second[0])
        self.assertIn("duplicate", second[1])
        self.assertIn("quarantined_violation RELATION_NOT_ALLOWED", second[2])
        self.assertNotIn(TOKEN, out + proc.stderr)

    def test_S5d_extractor_model_override_is_never_substituted(self):
        with StubGateway() as stub:
            stub.mode, stub.content = "ok", json.dumps(CANNED[:1])
            proc = run_check(clean_env(CF_AIG_TOKEN=TOKEN, ONTOBRAIN_GATEWAY_BASE=stub.base,
                                       ONTOBRAIN_EXTRACTOR_MODEL="@cf/test/substitute"))
            requests = list(stub.requests)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(len(requests), 3)
        self.assertEqual([r["body"]["model"] for r in requests], [PINNED] * 3)
        self.assertNotIn("@cf/test/substitute", proc.stdout)
        self.assertEqual(proc.stdout.count("answer model: " + PINNED), 2)

    def test_S5d_token_echoed_by_model_never_reaches_output(self):
        with StubGateway() as stub:
            stub.mode, stub.content = "ok", "Sure. Your key is %s and Lena is in Data Platform." % TOKEN
            proc = run_check(clean_env(CF_AIG_TOKEN=TOKEN, ONTOBRAIN_GATEWAY_BASE=stub.base))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(proc.stdout.count("extraction_error: NON_JSON_OUTPUT"), 2)
        self.assertEqual(triple_lines(proc.stdout), [])
        self.assertNotIn(TOKEN, proc.stdout + proc.stderr)
        self.assertNotIn("found in the store", proc.stdout)


class S5HarnessNotRunTest(unittest.TestCase):
    def test_S5c_missing_base_reports_not_run_naming_the_variable(self):
        proc = run_check(clean_env(CF_AIG_TOKEN=TOKEN))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("NOT RUN", proc.stdout)
        self.assertIn("ONTOBRAIN_GATEWAY_BASE", proc.stdout)
        self.assertIn(PINNED, proc.stdout)
        self.assertNotIn("S5 RUN", proc.stdout)
        self.assertNotIn(TOKEN, proc.stdout + proc.stderr)

    def test_S5c_probe_connection_failure_reports_not_run_and_sends_nothing_more(self):
        with StubGateway() as stub:
            stub.mode = "close"
            proc = run_check(clean_env(CF_AIG_TOKEN=TOKEN, ONTOBRAIN_GATEWAY_BASE=stub.base))
            requests = list(stub.requests)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("NOT RUN", proc.stdout)
        self.assertNotIn("S5 RUN", proc.stdout)
        self.assertEqual(len(requests), 1)
        self.assertEqual(requests[0]["body"], EXPECTED_PROBE)
        self.assertNotIn(TOKEN, proc.stdout + proc.stderr)

    def test_S5c_probe_500_stops_before_any_extraction_call(self):
        with StubGateway() as stub:
            stub.mode, stub.status = "status", 500
            proc = run_check(clean_env(CF_AIG_TOKEN=TOKEN, ONTOBRAIN_GATEWAY_BASE=stub.base))
            requests = list(stub.requests)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("probe HTTP status: 500", proc.stdout)
        self.assertIn("NOT RUN", proc.stdout)
        self.assertEqual(len(requests), 1, "no extraction call after a failed probe")


if __name__ == "__main__":
    unittest.main()
