"""R4: the JSON HTTP API on the standard library http.server.

Run: PYTHONPATH=src python3 -m onto_brain.server [--store PATH] [--port PORT]
Requests are handled one at a time (HTTPServer is not threaded), which keeps
memory ids gapless; the store lock guards the library path as well.
"""

import argparse
import json
import os
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from . import DEFAULT_ONTOLOGY_PATH, DEFAULT_SEED_PATH
from .curation import contribute_text, contribute_triple
from .extraction import WorkersAIExtractor
from .ontology import OntologyError, load_ontology
from .queries import EntityNotFound, ask, dossier, path
from .seed import SeedError, load_seed
from .store import Store, StoreError

DEFAULT_PORT = 8765
DEFAULT_HOST = "127.0.0.1"
DEFAULT_STORE = "ontobrain-store.json"
MAX_BODY_BYTES = 1024 * 1024
QUARANTINED = ("quarantined_violation", "quarantined_conflict")


class ApiError(Exception):
    def __init__(self, status, code, detail):
        super().__init__(detail)
        self.status, self.code, self.detail = status, code, detail


def _required_strings(body, names):
    for name in names:
        value = body.get(name)
        if not isinstance(value, str) or not value:
            raise ApiError(400, "MISSING_FIELD", "field %s is missing or is not a non empty string" % name)


def _optional_strings(body, names):
    for name in names:
        value = body.get(name)
        if value is not None and not isinstance(value, str):
            raise ApiError(400, "MISSING_FIELD", "field %s must be a string when given" % name)


class OntoBrainHandler(BaseHTTPRequestHandler):
    server_version = "OntoBrain/1"

    # --- plumbing -------------------------------------------------------
    def log_message(self, format, *args):
        pass  # quiet by default; errors are reported in JSON answers

    def _send_json(self, status, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def send_error(self, code, message=None, explain=None):
        # Replaces the default HTML error page. An unsupported method is NOT_FOUND per R4.
        if code == 501:
            self._send_json(404, {"error": "NOT_FOUND", "detail": "unknown method %s" % self.command})
        else:
            self._send_json(code, {"error": "BAD_REQUEST", "detail": message or "bad request"})

    def _dispatch(self, routes):
        try:
            split = urllib.parse.urlsplit(self.path)
            handler, arg = self._route(routes, split.path)
            status, payload = handler(split, arg) if arg is not None else handler(split)
        except ApiError as err:
            status, payload = err.status, {"error": err.code, "detail": err.detail}
        except EntityNotFound as err:
            status, payload = 404, {"error": "ENTITY_NOT_FOUND", "detail": str(err)}
        except Exception as err:  # never leak a traceback into an answer
            sys.stderr.write("onto_brain.server: internal error %s\n" % type(err).__name__)
            status, payload = 500, {"error": "INTERNAL_ERROR", "detail": "the server could not complete the request"}
        self._send_json(status, payload)

    @staticmethod
    def _route(routes, url_path):
        if url_path in routes:
            return routes[url_path], None
        if "/entity/" in routes and url_path.startswith("/entity/"):
            name = urllib.parse.unquote(url_path[len("/entity/"):])
            if name:
                return routes["/entity/"], name
        raise ApiError(404, "NOT_FOUND", "no endpoint %s" % url_path)

    def _read_body(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            raise ApiError(400, "MALFORMED_BODY", "Content-Length is not a number") from None
        if length <= 0:
            raise ApiError(400, "MALFORMED_BODY", "the request has no body")
        if length > MAX_BODY_BYTES:
            raise ApiError(400, "MALFORMED_BODY", "the body is larger than %d bytes" % MAX_BODY_BYTES)
        raw = self.rfile.read(length)
        try:
            body = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            raise ApiError(400, "MALFORMED_BODY", "the body is not valid JSON") from None
        if not isinstance(body, dict):
            raise ApiError(400, "MALFORMED_BODY", "the body must be a JSON object")
        return body

    @staticmethod
    def _params(split, *names):
        query = urllib.parse.parse_qs(split.query, keep_blank_values=True)
        values = []
        for name in names:
            if name not in query:
                raise ApiError(400, "MISSING_PARAMETER", "query parameter %s is missing" % name)
            values.append(query[name][0])
        return values

    # --- endpoints ------------------------------------------------------
    def _post_triple(self, split):
        body = self._read_body()
        _required_strings(body, ("contributor", "subject", "relation", "object"))
        _optional_strings(body, ("subject_type", "object_type"))
        triple = {k: body[k] for k in ("subject", "relation", "object", "subject_type", "object_type")
                  if body.get(k) is not None}
        app = self.server
        return 200, contribute_triple(app.store, app.ontology, body["contributor"], triple)

    def _post_text(self, split):
        body = self._read_body()
        _required_strings(body, ("contributor", "text"))
        app = self.server
        return 200, contribute_text(app.store, app.ontology, body["contributor"], body["text"], app.extractor)

    def _get_entity(self, split, name):
        return 200, dossier(self.server.store, name)

    def _get_path(self, split):
        from_name, to_name = self._params(split, "from", "to")
        return 200, path(self.server.store, from_name, to_name)

    def _get_ask(self, split):
        entity, relation = self._params(split, "entity", "relation")
        return 200, ask(self.server.store, entity, relation)

    def _get_quarantine(self, split):
        memories = self.server.store.read()["memories"]
        return 200, {"quarantined": [m for m in memories if m.get("outcome") in QUARANTINED]}

    def do_GET(self):
        self._dispatch({"/entity/": self._get_entity, "/path": self._get_path,
                        "/ask": self._get_ask, "/quarantine": self._get_quarantine})

    def do_POST(self):
        self._dispatch({"/contribute/triple": self._post_triple, "/contribute/text": self._post_text})

    def _not_found(self):
        self._dispatch({})

    do_PUT = do_DELETE = do_PATCH = do_HEAD = do_OPTIONS = _not_found


class OntoBrainServer(HTTPServer):
    """An HTTPServer carrying the ontology, store and extractor its handlers use."""

    def __init__(self, address, ontology, store, extractor):
        self.ontology, self.store, self.extractor = ontology, store, extractor
        super().__init__(address, OntoBrainHandler)


def make_server(store_path, port=0, host=DEFAULT_HOST, extractor=None,
                ontology_path=DEFAULT_ONTOLOGY_PATH, seed_path=DEFAULT_SEED_PATH):
    """Load the ontology (fail closed), seed a missing store, and bind the server."""
    ontology = load_ontology(str(ontology_path))
    store = Store(store_path)
    if not store.path.exists():
        load_seed(store, ontology, str(seed_path))
    if extractor is None:
        extractor = WorkersAIExtractor(ontology)
    return OntoBrainServer((host, port), ontology, store, extractor)


def _port(value):
    try:
        port = int(value)
    except (TypeError, ValueError):
        raise argparse.ArgumentTypeError("port must be an integer, got %r" % value) from None
    if not 0 <= port <= 65535:
        raise argparse.ArgumentTypeError("port must be between 0 and 65535, got %d" % port)
    return port


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python3 -m onto_brain.server",
                                     description="OntoBrain v1 JSON API (ontology curated graph memory).")
    parser.add_argument("--store", default=os.environ.get("ONTOBRAIN_STORE") or DEFAULT_STORE,
                        help="store file path (env ONTOBRAIN_STORE, default %s)" % DEFAULT_STORE)
    parser.add_argument("--port", type=_port, default=os.environ.get("ONTOBRAIN_PORT") or DEFAULT_PORT,
                        help="port to listen on (env ONTOBRAIN_PORT, default %d)" % DEFAULT_PORT)
    parser.add_argument("--host", default=DEFAULT_HOST, help="address to bind (default %s)" % DEFAULT_HOST)
    args = parser.parse_args(argv)
    try:
        server = make_server(args.store, port=args.port, host=args.host)
    except (OntologyError, SeedError, StoreError, OSError) as exc:
        print("onto_brain.server: cannot start: %s" % exc, file=sys.stderr)
        return 2
    host, port = server.server_address[:2]
    print("OntoBrain serving on http://%s:%d (store %s)" % (host, port, Path(args.store).resolve()), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
