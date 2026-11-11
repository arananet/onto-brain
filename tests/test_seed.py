"""S6 a and b: the seed corpus meets R7 and loads idempotently."""

import json

from ob_helpers import (ONTOLOGY_PATH, SEED_PATH, need, read_data, TempDirCase, counts, mid, read_store, seed_components,
                        seed_entities, seed_facts)

S5_NAMES = {"Lena Ortiz", "Data Platform", "Project Kestrel"}


class S6SeedTest(TempDirCase):
    def test_S6a_seed_file_meets_r7_rules(self):
        facts = seed_facts()
        onto = read_data(ONTOLOGY_PATH)
        rels = onto["relations"]
        self.assertTrue(8 <= len(seed_entities()) <= 12, len(seed_entities()))
        self.assertTrue(10 <= len(facts) <= 14, len(facts))
        self.assertEqual({f["relation"] for f in facts}, set(rels), "every relation used")
        self.assertIn("reports_to", {f["relation"] for f in facts})
        self.assertGreaterEqual(len(seed_components()), 2)
        self.assertFalse(S5_NAMES & set(seed_entities()))
        types = {}
        functional_seen = set()
        triples = set()
        for f in facts:
            for key in ("subject", "relation", "object", "subject_type", "object_type"):
                self.assertIsInstance(f[key], str)
            rel = rels[f["relation"]]
            self.assertIn(f["subject_type"], rel["subject_types"], f)
            self.assertIn(f["object_type"], rel["object_types"], f)
            for name, t in ((f["subject"], f["subject_type"]), (f["object"], f["object_type"])):
                self.assertEqual(types.setdefault(name, t), t, "one type per name")
            triple = (f["subject"], f["relation"], f["object"])
            self.assertNotIn(triple, triples, "no repeated fact")
            triples.add(triple)
            if rel["functional"]:
                key = (f["subject"], f["relation"])
                self.assertNotIn(key, functional_seen, "no functional conflict")
                functional_seen.add(key)

    def test_S6a_load_into_empty_store_accepts_all_in_file_order(self):
        _, _, results = self.seeded()
        facts = seed_facts()
        self.assertEqual([r["outcome"] for r in results], ["accepted"] * len(facts))
        self.assertEqual([r["memory_id"] for r in results], [mid(i) for i in range(1, len(facts) + 1)])
        data = read_store(self.store_path)
        self.assertEqual([m["contributor"] for m in data["memories"]], ["seed"] * len(facts))
        edges = sorted(data["edges"], key=lambda e: e["memory_id"])
        self.assertEqual([(e["subject"], e["relation"], e["object"]) for e in edges],
                         [(f["subject"], f["relation"], f["object"]) for f in facts])
        self.assertEqual({e["contributor"] for e in edges}, {"seed"})
        self.assertEqual(len(data["nodes"]), len(seed_entities()))

    def test_S6b_second_load_adds_nothing_and_records_duplicates(self):
        store, onto, _ = self.seeded()
        before = counts(self.store_path)
        n = len(seed_facts())
        again = need("seed").load_seed(store, onto, str(SEED_PATH))
        self.assertEqual(counts(self.store_path), before)
        self.assertEqual([r["outcome"] for r in again], ["duplicate"] * n)
        self.assertEqual([r["refers_to"] for r in again], [mid(i) for i in range(1, n + 1)])
        memories = read_store(self.store_path)["memories"]
        self.assertEqual(len(memories), 2 * n)
        self.assertEqual([m["outcome"] for m in memories[n:]], ["duplicate"] * n)
