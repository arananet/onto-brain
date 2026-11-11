"""Supplementary scenario tests for wo-gh-1 (test-writer station).

These cover clauses of .openspec/specs/onto-brain/spec.md that the protected
base ref tests leave open. Each test names the scenario (S1 to S8) and the
requirement clause it proves. All tests call the real library and server in
src/onto_brain through the helpers in ob_helpers.py; nothing here builds its
own copy of the expected behaviour.
"""

import json
import os
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

from fake_extractor import FakeExtractor
from ob_helpers import (ONTOLOGY_PATH, REPO, SRC, TempDirCase, counts, env, memory_count, mid, need, q,
                        read_store, seed_facts, seed_of_type)
from stub_gateway import StubGateway

TOKEN = "supplement-token-41c2e8-never-store"
TEXT = "Lena Ortiz is a member of the Data Platform team."
LENA_MEMBER = {"subject": "Lena Ortiz", "relation": "member_of", "object": "Data Platform",
               "subject_type": "Person", "object_type": "Team"}


def stub_env(stub, **extra):
    values = dict(ONTOBRAIN_GATEWAY_BASE=stub.base, ANTHROPIC_BASE_URL=None, CF_AIG_TOKEN=TOKEN,
                  ONTOBRAIN_EXTRACTOR_MODEL=None)
    values.update(extra)
    return env(**values)


def functional_seed_fact(relation):
    """(index, fact) of the first seed fact using relation; memory id is mid(index + 1)."""
    return next((i, f) for i, f in enumerate(seed_facts()) if f["relation"] == relation)


class S1OntologySupplementTest(TempDirCase):
    def write_copy(self, mutate=None):
        data = json.loads(ONTOLOGY_PATH.read_text(encoding="utf-8"))
        if mutate:
            mutate(data)
        path = self.tmp / "ontology.json"
        path.write_text(json.dumps(data), encoding="utf-8")
        return path

    def test_S1b_unmodified_copy_loads_positive_control(self):
        """S1 b control: the same temp copy without the bad type loads, so the failure below is the type."""
        onto = need("ontology").load_ontology(str(self.write_copy()))
        self.assertEqual(set(onto.entity_types), {"Person", "Team", "Project", "Document", "Decision", "Concept"})
        self.assertFalse(self.store_path.exists())

    def test_S1b_undeclared_type_inside_object_list_fails_closed(self):
        """S1 b / R1: one undeclared type among several object types still fails, naming relation and type."""
        def mutate(data):
            data["relations"]["about"]["object_types"] = ["Project", "Gadget", "Concept"]
        path = self.write_copy(mutate)
        ontology = need("ontology")
        with self.assertRaises(ontology.OntologyError) as ctx:
            ontology.load_ontology(str(path))
        self.assertIn("about", str(ctx.exception))
        self.assertIn("Gadget", str(ctx.exception))
        self.assertFalse(self.store_path.exists(), "no store is created on a failed load")


class S2StoreSupplementTest(TempDirCase):
    def test_S2a_no_temp_file_after_mixed_outcomes(self):
        """S2 a / R2: after accepted, quarantined, duplicate and text writes no temp file remains."""
        store, onto, _ = self.seeded()
        self.contribute(store, onto, "agent-1", **LENA_MEMBER)
        self.contribute(store, onto, "agent-1", **dict(LENA_MEMBER, relation="mentors"))
        self.contribute(store, onto, "agent-1", **LENA_MEMBER)
        need("curation").contribute_text(store, onto, "agent-1", TEXT, FakeExtractor([LENA_MEMBER]))
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), ["store.json"])
        self.assertEqual(memory_count(self.store_path), len(seed_facts()) + 5)

    def test_S2a_memory_records_hold_payload_as_received_and_reason_only_when_quarantined(self):
        """S2 a / R2: payload is the contribution as received; reason appears only on quarantined records."""
        store, onto, _ = self.seeded()
        sent_ok = dict(LENA_MEMBER)
        sent_bad = dict(LENA_MEMBER, relation="owns")
        ok = self.contribute(store, onto, "agent-1", **sent_ok)
        bad = self.contribute(store, onto, "agent-1", **sent_bad)
        by_id = {m["memory_id"]: m for m in read_store(self.store_path)["memories"]}
        self.assertEqual(by_id[ok["memory_id"]]["payload"], sent_ok)
        self.assertNotIn("reason", by_id[ok["memory_id"]])
        self.assertEqual(by_id[bad["memory_id"]]["payload"], sent_bad)
        self.assertEqual((by_id[bad["memory_id"]]["outcome"], by_id[bad["memory_id"]].get("reason")),
                         ("quarantined_violation", "RELATION_NOT_ALLOWED"))

    def test_S2c_concurrent_http_contributions_get_unique_gapless_ids(self):
        """S2 c / R2: ids stay unique and gapless while the server handles concurrent requests."""
        self.seeded()
        self.start_server()
        n = len(seed_facts())
        workers = 12
        answers, errors = [], []

        def post(i):
            try:
                status, body, _ = self.http("POST", "/contribute/triple", {
                    "contributor": "agent-%d" % i, "subject": "Worker %02d" % i, "subject_type": "Person",
                    "relation": "member_of", "object": "Data Platform", "object_type": "Team"})
                answers.append((status, body))
            except Exception as exc:  # collected and asserted below
                errors.append(exc)

        threads = [threading.Thread(target=post, args=(i,)) for i in range(workers)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(30)
        self.assertEqual(errors, [])
        self.assertEqual({s for s, _ in answers}, {200})
        self.assertEqual({b["outcome"] for _, b in answers}, {"accepted"})
        got = sorted(b["memory_id"] for _, b in answers)
        self.assertEqual(got, [mid(i) for i in range(n + 1, n + workers + 1)])
        ids = [m["memory_id"] for m in read_store(self.store_path)["memories"]]
        self.assertEqual(ids, [mid(i) for i in range(1, n + workers + 1)])
        self.assertEqual(counts(self.store_path)[1], n + workers)


class S3HttpSupplementTest(TempDirCase):
    def test_S3f_duplicate_over_http_is_200_with_refers_to(self):
        """S3 f / R4: a duplicate is a 200 whose body carries outcome duplicate and refers_to."""
        self.seeded()
        self.start_server()
        before = counts(self.store_path)
        fact = seed_facts()[1]
        status, body, _ = self.http("POST", "/contribute/triple", dict(fact, contributor="agent-1"))
        self.assertEqual(status, 200)
        self.assertEqual(body, {"memory_id": mid(len(seed_facts()) + 1), "outcome": "duplicate", "refers_to": mid(2)})
        self.assertEqual(counts(self.store_path), before)

    def test_S3h_missing_parameters_on_path_and_ask(self):
        """S3 h / R4: every missing query parameter is 400 MISSING_PARAMETER; no memory record appended."""
        self.seeded()
        self.start_server()
        before = memory_count(self.store_path)
        person = q(seed_of_type("Person")[0])
        for path in ("/path?to=" + person, "/path", "/ask?entity=" + person, "/ask?relation=member_of", "/ask"):
            status, body, _ = self.http("GET", path)
            self.assertEqual((status, body["error"]), (400, "MISSING_PARAMETER"), path)
            self.assertIn("detail", body)
        self.assertEqual(memory_count(self.store_path), before)

    def test_S3h_each_missing_triple_field_is_named(self):
        """S3 h / R4: a body lacking subject, relation or object is 400 MISSING_FIELD naming that field."""
        self.seeded()
        self.start_server()
        before = memory_count(self.store_path)
        full = dict(LENA_MEMBER, contributor="agent-1")
        for name in ("contributor", "subject", "relation", "object"):
            body = {k: v for k, v in full.items() if k != name}
            status, answer, _ = self.http("POST", "/contribute/triple", body)
            self.assertEqual((status, answer["error"]), (400, "MISSING_FIELD"), name)
            self.assertIn(name, answer["detail"])
        self.assertEqual(memory_count(self.store_path), before)

    def test_S3h_malformed_text_body_and_unknown_methods(self):
        """S3 h / R4: malformed /contribute/text bodies are 400; PUT and PATCH are 404 NOT_FOUND."""
        self.seeded()
        fake = FakeExtractor([LENA_MEMBER])
        self.start_server(extractor=fake)
        before = memory_count(self.store_path)
        for raw in ("{not json", '"just a string"', "null"):
            status, body, _ = self.http("POST", "/contribute/text", raw=raw)
            self.assertEqual((status, body["error"]), (400, "MALFORMED_BODY"), raw)
        status, body, _ = self.http("POST", "/contribute/text", {"contributor": "agent-1", "text": 42})
        self.assertEqual((status, body["error"]), (400, "MISSING_FIELD"))
        self.assertIn("text", body["detail"])
        for method in ("PUT", "PATCH"):
            status, body, _ = self.http(method, "/contribute/triple", dict(LENA_MEMBER, contributor="agent-1"))
            self.assertEqual((status, body["error"]), (404, "NOT_FOUND"), method)
        self.assertEqual(fake.calls, [], "a malformed request never reaches the extractor")
        self.assertEqual(memory_count(self.store_path), before)


class S4HttpSupplementTest(TempDirCase):
    def test_S4_conflict_over_http_keeps_fact_and_original_repeat_is_duplicate(self):
        """S4 / R3 step 4 over HTTP: conflict is 200 quarantined_conflict, ask keeps X, repeat of X is duplicate."""
        self.seeded()
        self.start_server()
        idx, fact = functional_seed_fact("reports_to")
        x = mid(idx + 1)
        other = seed_of_type("Person", exclude=(fact["subject"], fact["object"]))[0]
        before = counts(self.store_path)
        status, body, _ = self.http("POST", "/contribute/triple", {
            "contributor": "agent-1", "subject": fact["subject"], "relation": "reports_to", "object": other})
        self.assertEqual(status, 200)
        self.assertEqual((body["outcome"], body["reason"], body["refers_to"]),
                         ("quarantined_conflict", "FUNCTIONAL_CONFLICT", x))
        status, answer, _ = self.http("GET", "/ask?entity=%s&relation=reports_to" % q(fact["subject"]))
        self.assertEqual(status, 200)
        self.assertEqual([(f["object"], f["memory_id"], f["contributor"]) for f in answer["facts"]],
                         [(fact["object"], x, "seed")])
        status, body, _ = self.http("POST", "/contribute/triple", dict(fact, contributor="agent-1"))
        self.assertEqual((body["outcome"], body["refers_to"]), ("duplicate", x))
        self.assertEqual(counts(self.store_path), before)
        status, quarantine, _ = self.http("GET", "/quarantine")
        self.assertEqual([m["outcome"] for m in quarantine["quarantined"]], ["quarantined_conflict"])


class S6PathOrderSupplementTest(TempDirCase):
    def build_diamond(self):
        """P and Q both work on two projects; memory id order differs from name order."""
        store, onto = self.new_store(), self.ontology()
        rows = [("Pia Lund", "Zeta Project"), ("Pia Lund", "Alpha Project"),
                ("Quinn Hale", "Alpha Project"), ("Quinn Hale", "Zeta Project")]
        for person, project in rows:
            r = self.contribute(store, onto, "agent-1", subject=person, subject_type="Person",
                                relation="works_on", object=project, object_type="Project")
            self.assertEqual(r["outcome"], "accepted")
        return store

    def test_S6d_tie_between_shortest_paths_follows_ascending_memory_id(self):
        """S6 d / R6: neighbours expand in ascending memory id, not name order, in either direction."""
        store = self.build_diamond()
        queries = need("queries")
        forward = queries.path(store, "Pia Lund", "Quinn Hale")
        self.assertEqual(forward["entities"], ["Pia Lund", "Zeta Project", "Quinn Hale"])
        self.assertEqual([e["memory_id"] for e in forward["edges"]], ["M-0001", "M-0004"])
        backward = queries.path(store, "Quinn Hale", "Pia Lund")
        self.assertEqual(backward["entities"], ["Quinn Hale", "Alpha Project", "Pia Lund"])
        self.assertEqual([e["memory_id"] for e in backward["edges"]], ["M-0003", "M-0002"])
        self.assertEqual(queries.path(store, "Pia Lund", "Quinn Hale"), forward)

    def test_S6d_path_over_http_matches_library(self):
        """S6 d / R4: GET /path with URL encoded names returns the library answer."""
        store = self.build_diamond()
        expected = need("queries").path(store, "Pia Lund", "Quinn Hale")
        self.start_server()
        status, body, _ = self.http("GET", "/path?from=%s&to=%s" % (q("Pia Lund"), q("Quinn Hale")))
        self.assertEqual((status, body), (200, expected))

    def test_S6c_dossier_over_http_matches_library_and_includes_object_side(self):
        """S6 c / R6: a Team dossier lists facts where it is the object, cited, in memory id order."""
        store, _, _ = self.seeded()
        team = seed_of_type("Team")[0]
        expected_ids = [mid(i) for i, f in enumerate(seed_facts(), start=1) if team in (f["subject"], f["object"])]
        library = need("queries").dossier(store, team)
        self.assertEqual([f["memory_id"] for f in library["facts"]], expected_ids)
        self.start_server()
        status, body, _ = self.http("GET", "/entity/" + q(team))
        self.assertEqual((status, body), (200, library))


class S7ExtractionSupplementTest(TempDirCase):
    def test_S7c_failed_extraction_appends_exactly_one_record_and_keeps_http_status(self):
        """S7 c / R5: a 500 adds one text memory and no triple memory; the status 500 is recorded."""
        store, onto, _ = self.seeded()
        before = memory_count(self.store_path)
        with StubGateway() as stub, stub_env(stub):
            stub.mode, stub.status = "status", 500
            extractor = need("extraction").WorkersAIExtractor(onto)
            result = need("curation").contribute_text(store, onto, "agent-1", TEXT, extractor)
        self.assertEqual((result["extraction_error"], result["candidates"]), ("HTTP_ERROR", []))
        memories = read_store(self.store_path)["memories"]
        self.assertEqual(len(memories), before + 1)
        record = memories[-1]
        self.assertEqual((record["kind"], record["outcome"]), ("text", "extraction_failed"))
        self.assertIn(500, list(record.values()), "the HTTP status is recorded on the text memory")

    def test_S7a_candidate_duplicate_of_seed_takes_r3_path(self):
        """S7 a / R5: an extracted candidate repeating a seed fact is recorded as duplicate with refers_to."""
        store, onto, _ = self.seeded()
        before = counts(self.store_path)
        fact = seed_facts()[0]
        result = need("curation").contribute_text(store, onto, "agent-1", TEXT, FakeExtractor([fact]))
        cand = result["candidates"][0]
        self.assertEqual((cand["outcome"], cand["refers_to"]), ("duplicate", mid(1)))
        self.assertEqual(cand["triple"], fact)
        self.assertEqual(counts(self.store_path), before)

    def test_S7c_failed_extraction_over_http_is_200_extraction_failed(self):
        """S7 c / R4: a failed extraction is still a 200 answer with the error code and no candidates."""
        self.seeded()
        before = counts(self.store_path)
        fake = FakeExtractor([], raw_output="not json", extraction_error="NON_JSON_OUTPUT")
        self.start_server(extractor=fake)
        status, body, _ = self.http("POST", "/contribute/text", {"contributor": "agent-1", "text": TEXT})
        self.assertEqual(status, 200)
        self.assertEqual((body["extraction_error"], body["candidates"], body["raw_output"]),
                         ("NON_JSON_OUTPUT", [], "not json"))
        self.assertEqual(read_store(self.store_path)["memories"][-1]["outcome"], "extraction_failed")
        self.assertEqual(counts(self.store_path), before)


class S8TokenSupplementTest(TempDirCase):
    def test_S8e_token_echoed_by_model_is_not_stored_or_returned(self):
        """S8 e / guardrail: even when the model output contains the token, store and result never hold it."""
        store, onto, _ = self.seeded()
        with StubGateway() as stub, stub_env(stub):
            stub.content = "my key is " + TOKEN
            extractor = need("extraction").WorkersAIExtractor(onto)
            result = need("curation").contribute_text(store, onto, "agent-1", TEXT, extractor)
            self.assertEqual(len(stub.requests), 1)
        self.assertEqual(result["extraction_error"], "NON_JSON_OUTPUT")
        self.assertNotIn(TOKEN, self.store_path.read_text(encoding="utf-8"))
        self.assertNotIn(TOKEN, json.dumps(result))

    def test_S8e_token_absent_after_http_error_over_server(self):
        """S8 e: a gateway error through POST /contribute/text leaks the token into no answer or store."""
        self.seeded()
        with StubGateway() as stub, stub_env(stub):
            stub.mode, stub.status = "status", 401
            self.start_server()  # extractor None: the real WorkersAIExtractor
            status, body, text = self.http("POST", "/contribute/text", {"contributor": "agent-1", "text": TEXT})
            self.assertEqual(stub.requests[0]["lower_headers"]["cf-aig-authorization"], "Bearer " + TOKEN)
        self.assertEqual((status, body["extraction_error"]), (200, "HTTP_ERROR"))
        self.assertNotIn(TOKEN, text)
        self.assertNotIn(TOKEN, self.store_path.read_text(encoding="utf-8"))


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class R4EntryPointSupplementTest(TempDirCase):
    """R4 / R8 entry point: python3 -m onto_brain.server honours --store/--port and the env variables."""

    def run_server(self, args, extra_env):
        child_env = {k: v for k, v in os.environ.items()
                     if k not in ("ONTOBRAIN_STORE", "ONTOBRAIN_PORT", "CF_AIG_TOKEN")}
        child_env["PYTHONPATH"] = str(SRC)
        child_env.update(extra_env)
        proc = subprocess.Popen([sys.executable, "-m", "onto_brain.server"] + args, cwd=str(REPO), env=child_env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        self.addCleanup(self.stop, proc)
        return proc

    @staticmethod
    def stop(proc):
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(10)
        proc.stderr.close()

    def get_quarantine(self, proc, port):
        deadline = time.time() + 15
        while time.time() < deadline:
            self.assertIsNone(proc.poll(), "server exited early")
            try:
                with urllib.request.urlopen("http://127.0.0.1:%d/quarantine" % port, timeout=2) as resp:
                    return resp.status, json.loads(resp.read().decode("utf-8"))
            except (urllib.error.URLError, ConnectionError):
                time.sleep(0.1)
        self.fail("server did not answer on port %d" % port)

    def check(self, args, extra_env, store_path, port):
        self.assertFalse(store_path.exists())
        proc = self.run_server(args, extra_env)
        self.assertEqual(self.get_quarantine(proc, port), (200, {"quarantined": []}))
        self.assertEqual(counts(store_path)[1], len(seed_facts()), "missing store seeded at startup")

    def test_S2_server_flags_store_and_port(self):
        store_path, port = self.tmp / "flag-store.json", free_port()
        self.check(["--store", str(store_path), "--port", str(port)], {}, store_path, port)

    def test_S2_server_env_store_and_port(self):
        store_path, port = self.tmp / "env-store.json", free_port()
        self.check([], {"ONTOBRAIN_STORE": str(store_path), "ONTOBRAIN_PORT": str(port)}, store_path, port)
