"""Local stub of the AI Gateway workers-ai route on 127.0.0.1 (S7). No external network."""

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class StubGateway:
    """Records every request; answers with a configurable status and message content.

    mode "ok": 200 with an OpenAI style body whose message content is self.content.
    mode "status": self.status with a small JSON body.
    mode "close": closes the connection without any answer.
    """

    def __init__(self):
        self.requests = []
        self.mode = "ok"
        self.status = 200
        self.content = "[]"
        stub = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                length = int(self.headers.get("Content-Length") or 0)
                raw = self.rfile.read(length).decode("utf-8")
                try:
                    body = json.loads(raw)
                except ValueError:
                    body = None
                stub.requests.append({"path": self.path, "headers": dict(self.headers.items()),
                                      "lower_headers": {k.lower(): v for k, v in self.headers.items()},
                                      "body": body, "raw": raw})
                if stub.mode == "close":
                    self.close_connection = True
                    try:
                        self.connection.shutdown(2)
                    except OSError:
                        pass
                    return
                if stub.mode == "status":
                    payload = json.dumps({"error": "stub failure"}).encode("utf-8")
                    self.send_response(stub.status)
                else:
                    payload = json.dumps({"choices": [{"index": 0, "message": {"role": "assistant", "content": stub.content}}]}).encode("utf-8")
                    self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    @property
    def base(self):
        return "http://127.0.0.1:%d" % self.server.server_address[1]

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(5)
