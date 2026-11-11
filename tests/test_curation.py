"""S3 a to f and S4: violations quarantined, duplicates recorded, functional conflicts kept out (R3)."""

from ob_helpers import TempDirCase, counts, mid, need, read_store, seed_facts, seed_of_type


class CurationCase(TempDirCase):
    def assert_rejected(self, outcome, reason=None, refers_to=None, contributor="agent-1", **triple):
        store, onto, _ = self.seeded()
        before = counts(self.store_path)
        before_edges = read_store(self.store_path)["edges"]
        result = self.contribute(store, onto, contributor, **triple)
        self.assertEqual(result["outcome"], outcome)
        if reason is not None:
            self.assertEqual(result["reason"], reason)
        if refers_to is not None:
            self.assertEqual(result["refers_to"], refers_to)
        record = read_store(self.store_path)["memories"][-1]
        self.assertEqual(record["memory_id"], result["memory_id"])
        self.assertEqual(record["outcome"], outcome)
        if reason is not None:
            self.assertEqual(record["reason"], reason)
        self.assertEqual(counts(self.store_path), before, "graph unchanged")
        self.assertEqual(read_store(self.store_path)["edges"], before_edges, "no edge changed")
        return result


class S3CurationTest(CurationCase):
    def test_S3a_relation_not_allowed(self):
        self.assert_rejected("quarantined_violation", "RELATION_NOT_ALLOWED", subject="Lena Ortiz", subject_type="Person",
                             relation="owns", object="Data Platform", object_type="Team")

    def test_S3b_unknown_entity_type(self):
        self.assert_rejected("quarantined_violation", "UNKNOWN_ENTITY_TYPE", subject="Lena Ortiz", subject_type="Robot",
                             relation="member_of", object="Data Platform", object_type="Team")

    def test_S3c_unknown_relation(self):
        self.assert_rejected("quarantined_violation", "UNKNOWN_RELATION", subject="Lena Ortiz", subject_type="Person",
                             relation="mentors", object="Data Platform", object_type="Team")

    def test_S3c_unknown_relation_checked_before_types(self):
        self.assert_rejected("quarantined_violation", "UNKNOWN_RELATION", subject="Lena Ortiz", subject_type="Robot",
                             relation="mentors", object="Data Platform", object_type="Team")

    def test_S3d_new_entity_without_type(self):
        team = seed_of_type("Team")[0]
        self.assert_rejected("quarantined_violation", "UNKNOWN_ENTITY_TYPE", subject="Omar Diaz",
                             relation="member_of", object=team, object_type="Team")

    def test_S3e_type_mismatch_with_stored_type(self):
        person = seed_of_type("Person")[0]
        document = seed_of_type("Document")[0]
        self.assert_rejected("quarantined_violation", "TYPE_MISMATCH", subject=person, subject_type="Person",
                             relation="works_on", object=document, object_type="Project")

    def test_S3e_relation_not_allowed_checked_before_type_mismatch(self):
        document = seed_of_type("Document")[0]
        team = seed_of_type("Team")[0]
        self.assert_rejected("quarantined_violation", "RELATION_NOT_ALLOWED", subject=document, subject_type="Person",
                             relation="works_on", object=team, object_type="Team")

    def test_S3f_exact_repeat_is_duplicate(self):
        fact = seed_facts()[0]
        result = self.assert_rejected("duplicate", refers_to=mid(1), **fact)
        self.assertNotIn("reason", result)

    def test_S3f_repeat_without_types_uses_stored_types(self):
        fact = dict(seed_facts()[-1])
        del fact["subject_type"], fact["object_type"]
        self.assert_rejected("duplicate", refers_to=mid(len(seed_facts())), **fact)

    def test_S3_existing_entity_without_type_is_accepted(self):
        store, onto, _ = self.seeded()
        team = seed_of_type("Team")[0]
        result = self.contribute(store, onto, "agent-1", subject="Lena Ortiz", subject_type="Person",
                                 relation="member_of", object=team)
        self.assertEqual(result["outcome"], "accepted")


class S4FunctionalConflictTest(CurationCase):
    def functional_case(self, relation, other_type):
        facts = seed_facts()
        idx = next(i for i, f in enumerate(facts) if f["relation"] == relation)
        fact = facts[idx]
        x = mid(idx + 1)
        others = seed_of_type(other_type, exclude=(fact["object"], fact["subject"]))
        other = others[0] if others else "Second %s" % other_type
        store, onto, _ = self.seeded()
        before = counts(self.store_path)
        result = self.contribute(store, onto, "agent-1", subject=fact["subject"], subject_type=fact["subject_type"],
                                 relation=relation, object=other, object_type=other_type)
        self.assertEqual(result["outcome"], "quarantined_conflict")
        self.assertEqual(result["reason"], "FUNCTIONAL_CONFLICT")
        self.assertEqual(result["refers_to"], x)
        self.assertEqual(counts(self.store_path), before)
        answer = need("queries").ask(store, fact["subject"], relation)
        self.assertEqual(len(answer["facts"]), 1)
        kept = answer["facts"][0]
        self.assertEqual((kept["object"], kept["memory_id"]), (fact["object"], x))
        record = read_store(self.store_path)["memories"][-1]
        self.assertEqual((record["outcome"], record["reason"]), ("quarantined_conflict", "FUNCTIONAL_CONFLICT"))

    def test_S4_reports_to_conflict_keeps_accepted_fact(self):
        self.functional_case("reports_to", "Person")

    def test_S4_owns_conflict_keeps_accepted_fact(self):
        self.functional_case("owns", "Team")

    def test_S4_non_functional_relation_allows_second_object(self):
        store, onto, _ = self.seeded()
        r1 = self.contribute(store, onto, "agent-1", subject="Lena Ortiz", subject_type="Person",
                             relation="member_of", object="Data Platform", object_type="Team")
        r2 = self.contribute(store, onto, "agent-1", subject="Lena Ortiz", subject_type="Person",
                             relation="member_of", object="Second Team", object_type="Team")
        self.assertEqual((r1["outcome"], r2["outcome"]), ("accepted", "accepted"))
