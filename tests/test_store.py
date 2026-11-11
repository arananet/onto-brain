"""S2 a and c: accepted contribution stored with provenance, atomic writes (R2, R3 step 5)."""

import re

from ob_helpers import TIMESTAMP_RE, TempDirCase, mid, node_type, read_store, seed_facts


class S2StoreTest(TempDirCase):
    def test_S2a_accepted_with_provenance_and_exact_store_shape(self):
        store, onto, _ = self.seeded()
        n = len(seed_facts())
        result = self.contribute(store, onto, "agent-1", subject="Lena Ortiz", subject_type="Person",
                                 relation="member_of", object="Data Platform", object_type="Team")
        self.assertEqual(result["outcome"], "accepted")
        self.assertEqual(result["memory_id"], mid(n + 1))
        self.assertNotIn("reason", result)

        data = read_store(self.store_path)
        self.assertEqual(set(data), {"memories", "nodes", "edges"})
        self.assertEqual(node_type(data["nodes"]["Lena Ortiz"]), "Person")
        self.assertEqual(node_type(data["nodes"]["Data Platform"]), "Team")
        edge = [e for e in data["edges"] if e["memory_id"] == mid(n + 1)]
        self.assertEqual(len(edge), 1)
        edge = edge[0]
        self.assertEqual((edge["subject"], edge["relation"], edge["object"]), ("Lena Ortiz", "member_of", "Data Platform"))
        self.assertEqual(edge["contributor"], "agent-1")
        self.assertRegex(edge["timestamp"], TIMESTAMP_RE)

        record = data["memories"][-1]
        self.assertEqual(record["memory_id"], mid(n + 1))
        self.assertEqual(record["contributor"], "agent-1")
        self.assertEqual(record["kind"], "triple")
        self.assertEqual(record["outcome"], "accepted")
        self.assertEqual(record["payload"]["subject"], "Lena Ortiz")
        self.assertRegex(record["timestamp"], TIMESTAMP_RE)

        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), ["store.json"], "no temp file remains")

    def test_S2c_memory_ids_are_gapless_in_arrival_order(self):
        store, onto, _ = self.seeded()
        self.contribute(store, onto, "agent-1", subject="Lena Ortiz", subject_type="Person",
                        relation="mentors", object="Data Platform", object_type="Team")
        self.contribute(store, onto, "agent-1", subject="Lena Ortiz", subject_type="Person",
                        relation="member_of", object="Data Platform", object_type="Team")
        ids = [m["memory_id"] for m in read_store(self.store_path)["memories"]]
        self.assertEqual(ids, [mid(i) for i in range(1, len(ids) + 1)])
        for i in ids:
            self.assertTrue(re.fullmatch(r"M-\d{4}", i))

    def test_S2_missing_store_is_empty_until_first_write(self):
        self.assertFalse(self.store_path.exists())
        store, onto = self.new_store(), self.ontology()
        self.assertFalse(self.store_path.exists(), "constructing a Store does not write")
        result = self.contribute(store, onto, "agent-1", subject="Lena Ortiz", subject_type="Person",
                                 relation="member_of", object="Data Platform", object_type="Team")
        self.assertEqual(result["memory_id"], "M-0001")
        self.assertEqual(len(read_store(self.store_path)["edges"]), 1)
