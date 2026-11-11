"""Shared helpers for the OntoBrain offline suite (wo-gh-1).

The spec fixes behaviour, not Python names. These tests pin the smallest
library contract that lets them call the real code. The builder implements
exactly these names:

onto_brain.ontology
    load_ontology(path) -> Ontology; raises OntologyError (an Exception
    subclass) and fails closed. Ontology.entity_types is a collection of str.
    Ontology.relations maps relation name -> object or dict exposing
    subject_types, object_types (collections of str) and functional (bool).
    data/ontology.json shape: {"entity_types": [...], "relations":
    {name: {"subject_types": [...], "object_types": [...], "functional": bool}}}.
onto_brain.store
    Store(path): the JSON store at path (may not exist yet). The file holds
    {"memories": [...], "nodes": {name: {"type": T} or T}, "edges": [...]}.
onto_brain.curation
    contribute_triple(store, ontology, contributor, triple) -> R3 result dict.
    triple is a dict with subject, relation, object and optional
    subject_type, object_type.
    contribute_text(store, ontology, contributor, text, extractor) -> R5 text
    result dict.
onto_brain.extraction
    ExtractionResult(model, raw_output, candidates, extraction_error,
    dropped=0, http_status=None) with attributes of the same names.
    WorkersAIExtractor(ontology): callable(text) -> ExtractionResult, reading
    CF_AIG_TOKEN, ONTOBRAIN_GATEWAY_BASE, ANTHROPIC_BASE_URL and
    ONTOBRAIN_EXTRACTOR_MODEL from the environment.
onto_brain.queries
    dossier(store, name), path(store, from_name, to_name),
    ask(store, entity, relation) -> R6 answer dicts; an unknown entity raises
    EntityNotFound (an Exception subclass) whose message names the entity.
onto_brain.seed
    load_seed(store, ontology, seed_path) -> list of R3 result dicts.
onto_brain.server
    make_server(store_path, port=0, host="127.0.0.1", extractor=None)
    -> a started-able http.server.HTTPServer subclass (serve_forever,
    shutdown, server_close, server_address). It loads data/ontology.json,
    seeds a missing store from data/seed.json, and uses extractor for
    /contribute/text (WorkersAIExtractor when None). main(argv) is the CLI.
"""

import contextlib
import importlib
import json
import os
import shutil
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from collections import deque
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
REPO = TESTS_DIR.parent
SRC = REPO / "src"
DATA = REPO / "data"
ONTOLOGY_PATH = DATA / "ontology.json"
SEED_PATH = DATA / "seed.json"

if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

TIMESTAMP_RE = r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$"
QUARANTINED = ("quarantined_violation", "quarantined_conflict")


def need(module):
    """Import onto_brain.<module>; fail the test (not error) when it is missing."""
    try:
        return importlib.import_module("onto_brain." + module)
    except ModuleNotFoundError as exc:
        raise AssertionError("onto_brain.%s is not implemented yet: %s" % (module, exc))


def mid(n):
    return "M-%04d" % n


def field(obj, key):
    """Read key from a dict or an attribute from an object."""
    if isinstance(obj, dict):
        return obj[key]
    return getattr(obj, key)


def node_type(value):
    return value if isinstance(value, str) else value["type"]


def read_store(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def counts(path):
    data = read_store(path)
    return len(data["nodes"]), len(data["edges"])


def memory_count(path):
    return len(read_store(path)["memories"])


def read_data(path):
    """Parse a data/ file; fail the test (not error) when the builder has not produced it."""
    if not Path(path).is_file():
        raise AssertionError("%s does not exist yet" % Path(path).relative_to(REPO))
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def seed_facts():
    data = read_data(SEED_PATH)
    if isinstance(data, dict):
        data = data["facts"]
    return data


def seed_entities():
    ents = {}
    for f in seed_facts():
        ents[f["subject"]] = f["subject_type"]
        ents[f["object"]] = f["object_type"]
    return ents


def seed_of_type(type_name, exclude=()):
    return sorted(n for n, t in seed_entities().items() if t == type_name and n not in exclude)


def seed_adjacency():
    """Undirected adjacency, each neighbour list in ascending seed memory id."""
    adj = {}
    for i, f in enumerate(seed_facts(), start=1):
        adj.setdefault(f["subject"], []).append((i, f["object"]))
        adj.setdefault(f["object"], []).append((i, f["subject"]))
    for v in adj.values():
        v.sort()
    return adj


def seed_distances(start):
    adj = seed_adjacency()
    dist = {start: 0}
    paths = {start: 1}
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        for _, nb in adj.get(cur, []):
            if nb not in dist:
                dist[nb] = dist[cur] + 1
                paths[nb] = paths[cur]
                queue.append(nb)
            elif dist[nb] == dist[cur] + 1:
                paths[nb] += paths[cur]
    return dist, paths


def reference_path(start, goal):
    """BFS with neighbours expanded in ascending memory id, marked on discovery."""
    adj = seed_adjacency()
    parent = {start: None}
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        if cur == goal:
            break
        for i, nb in adj.get(cur, []):
            if nb not in parent:
                parent[nb] = (cur, i)
                queue.append(nb)
    chain, ids = [goal], []
    while parent[chain[-1]] is not None:
        prev, i = parent[chain[-1]]
        ids.append(i)
        chain.append(prev)
    return list(reversed(chain)), list(reversed(ids))


def seed_components():
    adj = seed_adjacency()
    seen, comps = set(), []
    for start in sorted(adj):
        if start in seen:
            continue
        dist, _ = seed_distances(start)
        comps.append(sorted(dist))
        seen.update(dist)
    return comps


class TempDirCase(unittest.TestCase):
    """Each test gets a private temp dir and a store path inside it."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="ontobrain-test-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.store_path = self.tmp / "store.json"

    def ontology(self):
        return need("ontology").load_ontology(str(ONTOLOGY_PATH))

    def new_store(self):
        return need("store").Store(str(self.store_path))

    def seeded(self):
        """Return (store, ontology, seed results) for a store seeded from data/seed.json."""
        onto = self.ontology()
        store = self.new_store()
        results = need("seed").load_seed(store, onto, str(SEED_PATH))
        return store, onto, results

    def contribute(self, store, onto, contributor, **triple):
        return need("curation").contribute_triple(store, onto, contributor, triple)

    def start_server(self, extractor=None):
        server_mod = need("server")
        srv = server_mod.make_server(str(self.store_path), port=0, host="127.0.0.1", extractor=extractor)
        thread = threading.Thread(target=srv.serve_forever, daemon=True)
        thread.start()

        def stop():
            srv.shutdown()
            srv.server_close()
            thread.join(5)

        self.addCleanup(stop)
        self.base_url = "http://127.0.0.1:%d" % srv.server_address[1]
        return srv

    def http(self, method, path, body=None, raw=None):
        """Send a request; return (status, parsed JSON, raw text). Asserts JSON content type."""
        data = None
        if raw is not None:
            data = raw.encode("utf-8")
        elif body is not None:
            data = json.dumps(body).encode("utf-8")
        req = urllib.request.Request(self.base_url + path, data=data, method=method)
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                status, ctype, text = resp.status, resp.headers.get("Content-Type", ""), resp.read().decode("utf-8")
        except urllib.error.HTTPError as err:
            status, ctype, text = err.code, err.headers.get("Content-Type", ""), err.read().decode("utf-8")
        self.assertIn("application/json", ctype, "R4: every answer is JSON (%s %s)" % (method, path))
        self.assertNotIn("Traceback", text)
        return status, json.loads(text), text


def q(value):
    return urllib.parse.quote(value, safe="")


@contextlib.contextmanager
def env(**values):
    """Temporarily set (str) or remove (None) environment variables."""
    saved = {k: os.environ.get(k) for k in values}
    try:
        for k, v in values.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        yield
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
