"""S6 c, d, f, g: dossier, path and ask return cited, deterministic facts (R6)."""

from ob_helpers import (TIMESTAMP_RE, TempDirCase, mid, need, reference_path, seed_adjacency,
                        seed_distances, seed_entities, seed_facts, seed_of_type)

FACT_KEYS = {"subject", "relation", "object", "memory_id", "contributor", "timestamp"}


def seed_ids_touching(name):
    return [mid(i) for i, f in enumerate(seed_facts(), start=1) if name in (f["subject"], f["object"])]


def two_hop_pair():
    """First pair (in name order) at distance >= 2, preferring a unique shortest path."""
    best = None
    for a in sorted(seed_adjacency()):
        dist, paths = seed_distances(a)
        for b in sorted(dist):
            if dist[b] >= 2:
                if paths[b] == 1:
                    return a, b, dist[b], True
                best = best or (a, b, dist[b], False)
    return best


class S6QueryTest(TempDirCase):
    def assert_cited(self, fact):
        self.assertEqual(set(fact), FACT_KEYS)
        self.assertRegex(fact["memory_id"], r"^M-\d{4}$")
        self.assertRegex(fact["timestamp"], TIMESTAMP_RE)

    def test_S6c_dossier_of_seeded_person(self):
        store, _, _ = self.seeded()
        person = max(seed_of_type("Person"), key=lambda p: (len(seed_ids_touching(p)), p))
        answer = need("queries").dossier(store, person)
        self.assertEqual(answer["entity"], {"name": person, "type": "Person"})
        self.assertEqual([f["memory_id"] for f in answer["facts"]], seed_ids_touching(person))
        facts = seed_facts()
        for fact in answer["facts"]:
            self.assert_cited(fact)
            self.assertEqual(fact["contributor"], "seed")
            src = facts[int(fact["memory_id"][2:]) - 1]
            self.assertEqual((fact["subject"], fact["relation"], fact["object"]),
                             (src["subject"], src["relation"], src["object"]))

    def test_S6d_path_through_two_or_more_edges(self):
        store, _, _ = self.seeded()
        pair = two_hop_pair()
        self.assertIsNotNone(pair, "seed must hold two entities at distance 2 or more")
        a, b, distance, unique = pair
        queries = need("queries")
        answer = queries.path(store, a, b)
        self.assertIs(answer["found"], True)
        ents, edges = answer["entities"], answer["edges"]
        self.assertEqual((ents[0], ents[-1]), (a, b))
        self.assertEqual(len(ents), distance + 1, "BFS returns a shortest path")
        self.assertEqual(len(edges), distance)
        for i, edge in enumerate(edges):
            self.assert_cited(edge)
            self.assertEqual({edge["subject"], edge["object"]}, {ents[i], ents[i + 1]}, "edges in chain order")
        if unique:
            exp_ents, exp_ids = reference_path(a, b)
            self.assertEqual(ents, exp_ents)
            self.assertEqual([e["memory_id"] for e in edges], [mid(i) for i in exp_ids])
        self.assertEqual(queries.path(store, a, b), answer, "deterministic")

    def test_S6d_path_to_self(self):
        store, _, _ = self.seeded()
        person = seed_of_type("Person")[0]
        self.assertEqual(need("queries").path(store, person, person),
                         {"found": True, "entities": [person], "edges": []})

    def test_S6e_no_path_between_components_library(self):
        from ob_helpers import seed_components
        store, _, _ = self.seeded()
        comps = seed_components()
        self.assertEqual(need("queries").path(store, comps[0][0], comps[1][0]), {"found": False, "result": "NO_PATH"})

    def test_S6f_ask_person_member_of(self):
        store, _, _ = self.seeded()
        facts = seed_facts()
        person = next(f["subject"] for f in facts if f["relation"] == "member_of")
        expected = [mid(i) for i, f in enumerate(facts, start=1) if f["subject"] == person and f["relation"] == "member_of"]
        answer = need("queries").ask(store, person, "member_of")
        self.assertEqual((answer["entity"], answer["relation"]), (person, "member_of"))
        self.assertEqual([f["memory_id"] for f in answer["facts"]], expected)
        for fact in answer["facts"]:
            self.assert_cited(fact)
            self.assertEqual(fact["relation"], "member_of")

    def test_S6f_ask_team_works_on_is_empty(self):
        store, _, _ = self.seeded()
        team = seed_of_type("Team")[0]
        self.assertEqual(need("queries").ask(store, team, "works_on"),
                         {"entity": team, "relation": "works_on", "facts": []})

    def test_S6g_unknown_entity_not_found(self):
        store, _, _ = self.seeded()
        queries = need("queries")
        known = sorted(seed_entities())[0]
        for call in (lambda: queries.dossier(store, "Nobody Here"),
                     lambda: queries.path(store, "Nobody Here", known),
                     lambda: queries.path(store, known, "Nobody Here"),
                     lambda: queries.ask(store, "Nobody Here", "member_of")):
            with self.assertRaises(queries.EntityNotFound) as ctx:
                call()
            self.assertIn("Nobody Here", str(ctx.exception))
