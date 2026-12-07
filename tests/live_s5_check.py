"""S5: free text contribution through the live extractor (R5 live path).

Run from the repository root: python3 tests/live_s5_check.py
Not discovered by the offline suite (its name does not start with test_).
Exit 0 when S5 is RUN or NOT RUN with evidence; exit 1 when the run is invalid
(for example the answering model is not the pinned model). The CF_AIG_TOKEN
value is never printed or written anywhere.
"""

import json
import os
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
REPO = TESTS_DIR.parent
sys.path.insert(0, str(REPO / "src"))

PINNED = "@cf/meta/llama-3.2-3b-instruct"
USER_AGENT = "onto-brain/1"
TEXT_1 = "Lena Ortiz is a member of the Data Platform team and works on Project Kestrel."
TEXT_2 = "Project Kestrel reports to Lena Ortiz."
EXPECTED_1 = [("Lena Ortiz", "member_of", "Data Platform"), ("Lena Ortiz", "works_on", "Project Kestrel")]
EXPECTED_2 = [("Project Kestrel", "reports_to", "Lena Ortiz")]


def redact(text, token):
    text = str(text)
    return text.replace(token, "[REDACTED]") if token else text


def resolve_base():
    base = os.environ.get("ONTOBRAIN_GATEWAY_BASE", "").strip()
    if base:
        return base.rstrip("/")
    anthropic = os.environ.get("ANTHROPIC_BASE_URL", "").strip().rstrip("/")
    if anthropic.endswith("/anthropic"):
        return anthropic[: -len("/anthropic")]
    return ""


def post_json(url, body, headers=None, timeout=30):
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", USER_AGENT)
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        return err.code, err.read().decode("utf-8", "replace")


def main():
    try:
        from onto_brain import extraction, ontology, server
    except Exception as exc:  # the library is required for part b
        print("S5 ERROR: onto_brain is not importable: %s" % exc)
        return 2

    # S5 runs with ONTOBRAIN_EXTRACTOR_MODEL unset: the pinned model only, never a substitute.
    os.environ.pop("ONTOBRAIN_EXTRACTOR_MODEL", None)
    token = os.environ.get("CF_AIG_TOKEN", "")
    base = resolve_base()
    print("pinned model: %s" % PINNED)
    if not token:
        print("S5 NOT RUN: missing CF_AIG_TOKEN; probe HTTP status: none; probe body excerpt: (no request sent)")
        return 0
    if not base:
        print("S5 NOT RUN: missing ONTOBRAIN_GATEWAY_BASE (or ANTHROPIC_BASE_URL ending in /anthropic); "
              "probe HTTP status: none; probe body excerpt: (no request sent)")
        return 0

    url = base + "/workers-ai/v1/chat/completions"
    probe = {"model": PINNED, "messages": [{"role": "user", "content": "Reply with the word ok."}], "max_tokens": 8}
    try:
        status, body = post_json(url, probe, {"cf-aig-authorization": "Bearer " + token})
    except Exception as exc:
        print("probe HTTP status: none")
        print("S5 NOT RUN: probe call failed: %s" % redact(exc, token)[:300])
        return 0
    print("probe HTTP status: %s" % status)
    if status != 200:
        print("S5 NOT RUN: probe body excerpt: %s" % redact(body, token)[:300])
        return 0

    tmp = Path(tempfile.mkdtemp(prefix="ontobrain-s5-"))
    store_path = tmp / "store.json"
    onto = ontology.load_ontology(str(REPO / "data" / "ontology.json"))
    srv = server.make_server(str(store_path), port=0, host="127.0.0.1", extractor=extraction.WorkersAIExtractor(onto))
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    local = "http://127.0.0.1:%d/contribute/text" % srv.server_address[1]
    ok = True
    try:
        for text, expected in ((TEXT_1, EXPECTED_1), (TEXT_2, EXPECTED_2)):
            status, raw = post_json(local, {"contributor": "live-s5", "text": text}, timeout=60)
            print("---")
            print("text: %s" % text)
            print("server status: %s" % status)
            answer = json.loads(raw)
            print("answer model: %s" % answer.get("model"))
            print("extraction_error: %s" % answer.get("extraction_error"))
            print("raw extraction: %s" % redact(answer.get("raw_output"), token))
            print("expected triples: %s" % expected)
            extracted = [(c["triple"].get("subject"), c["triple"].get("relation"), c["triple"].get("object"))
                         for c in answer.get("candidates", [])]
            print("extracted triples: %s" % extracted)
            for c in answer.get("candidates", []):
                t = c["triple"]
                print("triple %s (%s) %s %s (%s): %s %s %s" % (
                    t.get("subject"), t.get("subject_type"), t.get("relation"), t.get("object"), t.get("object_type"),
                    c.get("memory_id"), c.get("outcome"), c.get("reason", "")))
            if answer.get("model") != PINNED:
                print("S5 INVALID: answering model %s is not the pinned model" % answer.get("model"))
                ok = False
    finally:
        srv.shutdown()
        srv.server_close()
    if token in store_path.read_text(encoding="utf-8"):
        print("S5 INVALID: the token value was found in the store")
        ok = False
    print("S5 RUN" if ok else "S5 RUN (invalid, see above)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
