"""R4 HTTP API: S2 b, S3 g and h, S6 e and g over HTTP, POST /contribute/text."""

from fake_extractor import FakeExtractor
from ob_helpers import (TIMESTAMP_RE, TempDirCase, counts, memory_count, mid, q, read_store,
                        seed_components, seed_entities, seed_facts, seed_of_type)


class S2ServerTest(TempDirCase):
    def test_S2b_post_triple_then_dossier_with_citations(self):
        store, onto, _ = self.seeded()
        n = len(seed_facts())
        first = self.contribute(store, onto, "agent-1", subject="Lena Ortiz", subject_type="Person",
                                relation="member_of", object="Data Platform", object_type="Team")
        self.start_server()
        status, body, _ = self.http("POST", "/contribute/triple", {
            "contributor": "agent-2", "subject": "Lena Ortiz", "relation": "works_on",
            "object": "Project Kestrel", "object_type": "Project"})
        self.assertEqual(status, 200)
        self.assertEqual(body, {"memory_id": mid(n + 2), "outcome": "accepted"})
        # S2c: consecutive across library and HTTP
        self.assertEqual([first["memory_id"], body["memory_id"]], [mid(n + 1), mid(n + 2)])

        status, dossier, _ = self.http("GET", "/entity/" + q("Lena Ortiz"))
        self.assertEqual(status, 200)
        self.assertEqual(dossier["entity"], {"name": "Lena Ortiz", "type": "Person"})
        got = [(f["relation"], f["object"], f["memory_id"], f["contributor"]) for f in dossier["facts"]]
        self.assertEqual(got, [("member_of", "Data Platform", mid(n + 1), "agent-1"),
                               ("works_on", "Project Kestrel", mid(n + 2), "agent-2")])
        for f in dossier["facts"]:
            self.assertRegex(f["timestamp"], TIMESTAMP_RE)

    def test_S2_server_seeds_missing_store_at_startup(self):
        self.assertFalse(self.store_path.exists())
        self.start_server()
        self.assertEqual(counts(self.store_path)[1], len(seed_facts()))
        status, body, _ = self.http("GET", "/quarantine")
        self.assertEqual((status, body), (200, {"quarantined": []}))


class S3ServerTest(TempDirCase):
    def test_S3g_quarantine_lists_violations_not_duplicates(self):
        store, onto, _ = self.seeded()
        team, person, document = seed_of_type("Team")[0], seed_of_type("Person")[0], seed_of_type("Document")[0]
        cases = [
            (dict(subject="Lena Ortiz", subject_type="Person", relation="owns", object="Data Platform", object_type="Team"), "RELATION_NOT_ALLOWED"),
            (dict(subject="Lena Ortiz", subject_type="Robot", relation="member_of", object="Data Platform", object_type="Team"), "UNKNOWN_ENTITY_TYPE"),
            (dict(subject="Lena Ortiz", subject_type="Person", relation="mentors", object="Data Platform", object_type="Team"), "UNKNOWN_RELATION"),
            (dict(subject="Omar Diaz", relation="member_of", object=team, object_type="Team"), "UNKNOWN_ENTITY_TYPE"),
            (dict(subject=person, subject_type="Person", relation="works_on", object=document, object_type="Project"), "TYPE_MISMATCH"),
        ]
        expected = []
        for triple, reason in cases:
            r = self.contribute(store, onto, "agent-1", **triple)
            expected.append((r["memory_id"], reason))
        dup = self.contribute(store, onto, "agent-1", **seed_facts()[0])
        self.assertEqual(dup["outcome"], "duplicate")
        self.start_server()
        status, body, _ = self.http("GET", "/quarantine")
        self.assertEqual(status, 200)
        got = [(m["memory_id"], m["reason"]) for m in body["quarantined"]]
        self.assertEqual(got, expected)
        self.assertEqual({m["outcome"] for m in body["quarantined"]}, {"quarantined_violation"})
        self.assertNotIn(dup["memory_id"], [m["memory_id"] for m in body["quarantined"]])

    def test_S3h_malformed_requests_get_machine_readable_errors(self):
        self.seeded()
        self.start_server()
        before = memory_count(self.store_path)
        status, body, _ = self.http("POST", "/contribute/triple", raw="{not json")
        self.assertEqual((status, body["error"]), (400, "MALFORMED_BODY"))
        self.assertIn("detail", body)
        status, body, _ = self.http("POST", "/contribute/triple", {
            "subject": "Lena Ortiz", "subject_type": "Person", "relation": "member_of",
            "object": "Data Platform", "object_type": "Team"})
        self.assertEqual((status, body["error"]), (400, "MISSING_FIELD"))
        self.assertIn("contributor", body["detail"])
        known = sorted(seed_entities())[0]
        status, body, _ = self.http("GET", "/path?from=" + q(known))
        self.assertEqual((status, body["error"]), (400, "MISSING_PARAMETER"))
        status, body, _ = self.http("GET", "/nope")
        self.assertEqual((status, body["error"]), (404, "NOT_FOUND"))
        self.assertEqual(memory_count(self.store_path), before)

    def test_S3h_non_object_body_and_non_string_field(self):
        self.seeded()
        self.start_server()
        before = memory_count(self.store_path)
        status, body, _ = self.http("POST", "/contribute/triple", raw="[1, 2]")
        self.assertEqual((status, body["error"]), (400, "MALFORMED_BODY"))
        status, body, _ = self.http("POST", "/contribute/triple", {
            "contributor": "agent-1", "subject": "Lena Ortiz", "subject_type": "Person",
            "relation": 7, "object": "Data Platform", "object_type": "Team"})
        self.assertEqual((status, body["error"]), (400, "MISSING_FIELD"))
        self.assertIn("relation", body["detail"])
        status, body, _ = self.http("POST", "/contribute/text", {"contributor": "agent-1"})
        self.assertEqual((status, body["error"]), (400, "MISSING_FIELD"))
        self.assertIn("text", body["detail"])
        status, body, _ = self.http("DELETE", "/quarantine")
        self.assertEqual((status, body["error"]), (404, "NOT_FOUND"))
        self.assertEqual(memory_count(self.store_path), before)

    def test_S3_quarantined_contribution_is_200_over_http(self):
        self.seeded()
        self.start_server()
        status, body, _ = self.http("POST", "/contribute/triple", {
            "contributor": "agent-1", "subject": "Lena Ortiz", "subject_type": "Person",
            "relation": "owns", "object": "Data Platform", "object_type": "Team"})
        self.assertEqual(status, 200)
        self.assertEqual((body["outcome"], body["reason"]), ("quarantined_violation", "RELATION_NOT_ALLOWED"))


class S6ServerTest(TempDirCase):
    def test_S6e_no_path_is_200_over_http(self):
        self.seeded()
        self.start_server()
        comps = seed_components()
        status, body, _ = self.http("GET", "/path?from=%s&to=%s" % (q(comps[0][0]), q(comps[1][0])))
        self.assertEqual((status, body), (200, {"found": False, "result": "NO_PATH"}))

    def test_S6g_unknown_entity_is_404_over_http(self):
        self.seeded()
        self.start_server()
        known = q(sorted(seed_entities())[0])
        nobody = q("Nobody Here")
        for path in ("/entity/" + nobody, "/path?from=%s&to=%s" % (nobody, known),
                     "/path?from=%s&to=%s" % (known, nobody), "/ask?entity=%s&relation=member_of" % nobody):
            status, body, _ = self.http("GET", path)
            self.assertEqual((status, body["error"]), (404, "ENTITY_NOT_FOUND"), path)
            self.assertIn("Nobody Here", body["detail"])

    def test_S6f_ask_over_http(self):
        self.seeded()
        self.start_server()
        team = seed_of_type("Team")[0]
        status, body, _ = self.http("GET", "/ask?entity=%s&relation=works_on" % q(team))
        self.assertEqual((status, body), (200, {"entity": team, "relation": "works_on", "facts": []}))


class S7ServerTest(TempDirCase):
    def test_S7a_post_contribute_text_with_fake_extractor(self):
        self.seeded()
        n = len(seed_facts())
        fake = FakeExtractor([
            {"subject": "Lena Ortiz", "relation": "member_of", "object": "Data Platform", "subject_type": "Person", "object_type": "Team"},
        ], raw_output="[raw]", model="fake/model-x")
        self.start_server(extractor=fake)
        status, body, _ = self.http("POST", "/contribute/text", {"contributor": "agent-3", "text": "Lena is in Data Platform."})
        self.assertEqual(status, 200)
        self.assertEqual(fake.calls, ["Lena is in Data Platform."])
        self.assertEqual((body["memory_id"], body["model"], body["raw_output"], body["extraction_error"]),
                         (mid(n + 1), "fake/model-x", "[raw]", None))
        self.assertEqual(len(body["candidates"]), 1)
        cand = body["candidates"][0]
        self.assertEqual((cand["memory_id"], cand["outcome"]), (mid(n + 2), "accepted"))
        self.assertEqual(cand["triple"]["subject"], "Lena Ortiz")
        self.assertEqual(read_store(self.store_path)["memories"][-1]["source_memory_id"], mid(n + 1))
