"""S7 (R5 offline) and S8 e: defensive extraction through the R3 path, token never stored."""

import json

from fake_extractor import FakeExtractor
from ob_helpers import TempDirCase, counts, env, mid, need, read_store, seed_facts
from stub_gateway import StubGateway

TOKEN = "test-token-7f3a9c-do-not-store"
PINNED = "@cf/meta/llama-3.1-8b-instruct"
TYPES = ["Person", "Team", "Project", "Document", "Decision", "Concept"]
RELATIONS = ["member_of", "reports_to", "works_on", "owns", "authored", "about"]
VALID = [
    {"subject": "Lena Ortiz", "relation": "member_of", "object": "Data Platform", "subject_type": "Person", "object_type": "Team"},
    {"subject": "Lena Ortiz", "relation": "works_on", "object": "Project Kestrel", "subject_type": "Person", "object_type": "Project"},
]
NOT_ALLOWED = {"subject": "Project Kestrel", "relation": "reports_to", "object": "Lena Ortiz", "subject_type": "Project", "object_type": "Person"}
TEXT = "Lena Ortiz is a member of the Data Platform team and works on Project Kestrel."


def gateway_env(stub, **extra):
    values = dict(ONTOBRAIN_GATEWAY_BASE=stub.base, ANTHROPIC_BASE_URL=None, CF_AIG_TOKEN=TOKEN,
                  ONTOBRAIN_EXTRACTOR_MODEL=None)
    values.update(extra)
    return env(**values)


class S7FakeExtractorTest(TempDirCase):
    def test_S7a_text_candidates_take_the_r3_path(self):
        store, onto, _ = self.seeded()
        n = len(seed_facts())
        fake = FakeExtractor(VALID + [NOT_ALLOWED], raw_output="RAW-CANNED", model="fake/canned-model")
        result = need("curation").contribute_text(store, onto, "agent-1", TEXT, fake)
        self.assertEqual(fake.calls, [TEXT])
        text_id = mid(n + 1)
        cand_ids = [mid(n + 2), mid(n + 3), mid(n + 4)]
        self.assertEqual(result["memory_id"], text_id)
        self.assertEqual((result["model"], result["raw_output"], result["extraction_error"]),
                         ("fake/canned-model", "RAW-CANNED", None))
        self.assertEqual([c["memory_id"] for c in result["candidates"]], cand_ids)
        self.assertEqual([c["outcome"] for c in result["candidates"]], ["accepted", "accepted", "quarantined_violation"])
        self.assertEqual(result["candidates"][2]["reason"], "RELATION_NOT_ALLOWED")
        self.assertEqual(result["candidates"][0]["triple"]["object"], "Data Platform")

        memories = read_store(self.store_path)["memories"]
        text_rec = memories[n]
        self.assertEqual((text_rec["memory_id"], text_rec["kind"], text_rec["outcome"]), (text_id, "text", "extracted"))
        self.assertEqual(text_rec["payload"]["text"], TEXT)
        self.assertEqual((text_rec["model"], text_rec["raw_output"], text_rec["extraction_error"]),
                         ("fake/canned-model", "RAW-CANNED", None))
        self.assertIn(cand_ids, list(text_rec.values()), "text record lists its candidate memory ids")
        triple_recs = memories[n + 1:]
        self.assertEqual([r["memory_id"] for r in triple_recs], cand_ids)
        self.assertEqual({r["source_memory_id"] for r in triple_recs}, {text_id})
        self.assertEqual({r["kind"] for r in triple_recs}, {"triple"})
        self.assertEqual({r["contributor"] for r in triple_recs}, {"agent-1"})
        self.assertEqual([r["outcome"] for r in triple_recs], ["accepted", "accepted", "quarantined_violation"])
        self.assertEqual(triple_recs[2]["reason"], "RELATION_NOT_ALLOWED")

    def test_S7a_failed_fake_extraction_records_extraction_failed(self):
        store, onto, _ = self.seeded()
        before = counts(self.store_path)
        fake = FakeExtractor([], raw_output="garbage", extraction_error="NON_JSON_OUTPUT")
        result = need("curation").contribute_text(store, onto, "agent-1", TEXT, fake)
        self.assertEqual((result["extraction_error"], result["candidates"]), ("NON_JSON_OUTPUT", []))
        rec = read_store(self.store_path)["memories"][-1]
        self.assertEqual((rec["kind"], rec["outcome"], rec["extraction_error"]), ("text", "extraction_failed", "NON_JSON_OUTPUT"))
        self.assertEqual(counts(self.store_path), before)


class S7WorkersAIRequestTest(TempDirCase):
    def call(self, stub, text=TEXT):
        extractor = need("extraction").WorkersAIExtractor(self.ontology())
        return extractor(text)

    def test_S7b_request_shape_route_auth_model_and_prompt(self):
        with StubGateway() as stub, gateway_env(stub):
            stub.content = json.dumps(VALID)
            result = self.call(stub)
        self.assertEqual(len(stub.requests), 1)
        req = stub.requests[0]
        self.assertEqual(req["path"], "/workers-ai/v1/chat/completions")
        self.assertEqual(req["lower_headers"].get("cf-aig-authorization"), "Bearer " + TOKEN)
        self.assertEqual(req["body"]["model"], PINNED)
        prompt = " ".join(str(m.get("content", "")) for m in req["body"]["messages"])
        for word in TYPES + RELATIONS:
            self.assertIn(word, prompt)
        self.assertIn(TEXT, prompt)
        self.assertEqual(result.model, PINNED)
        self.assertIsNone(result.extraction_error)
        self.assertEqual(result.candidates, VALID)
        self.assertEqual(result.raw_output, json.dumps(VALID))

    def test_S7b_model_override_from_env(self):
        with StubGateway() as stub, gateway_env(stub, ONTOBRAIN_EXTRACTOR_MODEL="@cf/test/model"):
            result = self.call(stub)
        self.assertEqual(stub.requests[0]["body"]["model"], "@cf/test/model")
        self.assertEqual(result.model, "@cf/test/model")

    def test_S7b_base_derived_from_anthropic_base_url(self):
        with StubGateway() as stub, gateway_env(stub, ONTOBRAIN_GATEWAY_BASE=None, ANTHROPIC_BASE_URL=stub.base + "/anthropic"):
            result = self.call(stub)
        self.assertEqual(len(stub.requests), 1)
        self.assertEqual(stub.requests[0]["path"], "/workers-ai/v1/chat/completions")
        self.assertIsNone(result.extraction_error)


class S7DefensiveTest(TempDirCase):
    def contribute_via_stub(self, stub):
        store, onto, _ = self.seeded()
        before = counts(self.store_path)
        extractor = need("extraction").WorkersAIExtractor(onto)
        result = need("curation").contribute_text(store, onto, "agent-1", TEXT, extractor)
        rec = read_store(self.store_path)["memories"][-1]
        self.assertEqual((rec["kind"], rec["outcome"]), ("text", "extraction_failed"))
        self.assertEqual(rec["extraction_error"], result["extraction_error"])
        self.assertEqual(result["candidates"], [])
        self.assertEqual(counts(self.store_path), before)
        self.assertNotIn(TOKEN, self.store_path.read_text(encoding="utf-8"))
        self.assertNotIn(TOKEN, json.dumps(result))
        return result

    def direct(self):
        return need("extraction").WorkersAIExtractor(self.ontology())(TEXT)

    def test_S7c_status_500_is_http_error(self):
        with StubGateway() as stub, gateway_env(stub):
            stub.mode, stub.status = "status", 500
            r = self.direct()
            self.assertEqual((r.extraction_error, r.candidates, r.http_status), ("HTTP_ERROR", [], 500))
            self.assertEqual(self.contribute_via_stub(stub)["extraction_error"], "HTTP_ERROR")

    def test_S7c_prose_content_is_non_json_output(self):
        with StubGateway() as stub, gateway_env(stub):
            stub.content = "I think Lena is in Data Platform"
            r = self.direct()
            self.assertEqual((r.extraction_error, r.candidates), ("NON_JSON_OUTPUT", []))
            self.assertEqual(r.raw_output, "I think Lena is in Data Platform")
            self.assertEqual(self.contribute_via_stub(stub)["extraction_error"], "NON_JSON_OUTPUT")

    def test_S7c_json_object_not_list_is_non_json_output(self):
        with StubGateway() as stub, gateway_env(stub):
            stub.content = '{"subject": "x"}'
            r = self.direct()
            self.assertEqual((r.extraction_error, r.candidates), ("NON_JSON_OUTPUT", []))
            self.assertEqual(self.contribute_via_stub(stub)["extraction_error"], "NON_JSON_OUTPUT")

    def test_S7c_closed_connection_is_call_failed(self):
        with StubGateway() as stub, gateway_env(stub):
            stub.mode = "close"
            r = self.direct()
            self.assertEqual((r.extraction_error, r.candidates), ("CALL_FAILED", []))
            self.assertEqual(self.contribute_via_stub(stub)["extraction_error"], "CALL_FAILED")

    def test_S7c_token_missing_sends_no_request(self):
        for empty in (None, ""):
            with StubGateway() as stub, gateway_env(stub, CF_AIG_TOKEN=empty):
                r = self.direct()
                self.assertEqual((r.extraction_error, r.candidates), ("TOKEN_MISSING", []))
                self.assertEqual(stub.requests, [])

    def test_S7c_token_missing_contribution_records_failure(self):
        with StubGateway() as stub, gateway_env(stub, CF_AIG_TOKEN=None):
            self.assertEqual(self.contribute_via_stub(stub)["extraction_error"], "TOKEN_MISSING")
            self.assertEqual(stub.requests, [])

    def test_S7c_no_base_is_gateway_not_configured(self):
        with StubGateway() as stub, gateway_env(stub, ONTOBRAIN_GATEWAY_BASE=None, ANTHROPIC_BASE_URL=None):
            r = self.direct()
            self.assertEqual((r.extraction_error, r.candidates), ("GATEWAY_NOT_CONFIGURED", []))
            self.assertEqual(self.contribute_via_stub(stub)["extraction_error"], "GATEWAY_NOT_CONFIGURED")
            self.assertEqual(stub.requests, [])

    def test_S7d_fenced_json_list_yields_candidates(self):
        with StubGateway() as stub, gateway_env(stub):
            stub.content = "  ```json\n" + json.dumps(VALID) + "\n```  "
            r = self.direct()
        self.assertIsNone(r.extraction_error)
        self.assertEqual(r.candidates, VALID)
        self.assertEqual(r.dropped, 0)

    def test_S7d_invalid_element_is_dropped_and_counted(self):
        broken = {k: v for k, v in VALID[1].items() if k != "object_type"}
        with StubGateway() as stub, gateway_env(stub):
            stub.content = json.dumps([VALID[0], broken])
            r = self.direct()
        self.assertIsNone(r.extraction_error)
        self.assertEqual(r.candidates, [VALID[0]])
        self.assertEqual(r.dropped, 1)


class S8TokenNeverStoredTest(TempDirCase):
    def test_S8e_token_absent_from_store_and_result_after_success(self):
        store, onto, _ = self.seeded()
        with StubGateway() as stub, gateway_env(stub):
            stub.content = json.dumps(VALID + [NOT_ALLOWED])
            extractor = need("extraction").WorkersAIExtractor(onto)
            result = need("curation").contribute_text(store, onto, "agent-1", TEXT, extractor)
        self.assertEqual([c["outcome"] for c in result["candidates"]], ["accepted", "accepted", "quarantined_violation"])
        self.assertEqual(result["model"], PINNED)
        self.assertNotIn(TOKEN, self.store_path.read_text(encoding="utf-8"))
        self.assertNotIn(TOKEN, json.dumps(result))
