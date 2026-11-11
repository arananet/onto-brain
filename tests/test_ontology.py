"""S1: ontology loads and self validation fails closed (R1)."""

import json

from ob_helpers import ONTOLOGY_PATH, TempDirCase, field, need, read_data

EXPECTED_TYPES = {"Person", "Team", "Project", "Document", "Decision", "Concept"}
EXPECTED_RELATIONS = {
    "member_of": ({"Person"}, {"Team"}, False),
    "reports_to": ({"Person"}, {"Person"}, True),
    "works_on": ({"Person"}, {"Project"}, False),
    "owns": ({"Project"}, {"Team"}, True),
    "authored": ({"Person"}, {"Document"}, False),
    "about": ({"Document"}, {"Project", "Decision", "Concept"}, False),
}


class S1OntologyTest(TempDirCase):
    def write_copy(self, text):
        path = self.tmp / "ontology.json"
        path.write_text(text, encoding="utf-8")
        return path

    def raw_ontology(self):
        return read_data(ONTOLOGY_PATH)

    def assert_fails_closed(self, path, *must_contain):
        ontology = need("ontology")
        with self.assertRaises(ontology.OntologyError) as ctx:
            ontology.load_ontology(str(path))
        for text in must_contain:
            self.assertIn(text, str(ctx.exception))
        self.assertFalse(self.store_path.exists(), "fail closed: no store is created")

    def test_S1a_loads_exact_types_and_relations(self):
        onto = self.ontology()
        self.assertEqual(set(onto.entity_types), EXPECTED_TYPES)
        self.assertEqual(set(onto.relations), set(EXPECTED_RELATIONS))
        for name, (subj, obj, functional) in EXPECTED_RELATIONS.items():
            rel = onto.relations[name]
            self.assertEqual(set(field(rel, "subject_types")), subj, name)
            self.assertEqual(set(field(rel, "object_types")), obj, name)
            self.assertIs(bool(field(rel, "functional")), functional, name)

    def test_S1b_undeclared_type_in_relation_fails_closed(self):
        raw = self.raw_ontology()
        raw["relations"]["reports_to"]["object_types"] = ["Manager"]
        self.assert_fails_closed(self.write_copy(json.dumps(raw)), "reports_to", "Manager")

    def test_S1b_undeclared_subject_type_fails_closed(self):
        raw = self.raw_ontology()
        raw["relations"]["owns"]["subject_types"] = ["Program"]
        self.assert_fails_closed(self.write_copy(json.dumps(raw)), "owns", "Program")

    def test_S1c_invalid_json_fails_closed(self):
        self.assert_fails_closed(self.write_copy("{\"entity_types\": [\"Person\""))

    def test_S1c_missing_entity_types_fails_closed(self):
        raw = self.raw_ontology()
        del raw["entity_types"]
        self.assert_fails_closed(self.write_copy(json.dumps(raw)))

    def test_S1c_missing_relations_fails_closed(self):
        raw = self.raw_ontology()
        del raw["relations"]
        self.assert_fails_closed(self.write_copy(json.dumps(raw)))
