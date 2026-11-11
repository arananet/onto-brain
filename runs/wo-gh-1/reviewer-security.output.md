I wrote the security review to `runs/wo-gh-1/reviewer-security.review.json` with a verdict of **pass**. I read the code and did not run the test suite or start the server.

**Low-severity findings:**
- **No authentication on the HTTP API.** It binds to 127.0.0.1 by default, which is fine for v1. `--host` can expose it with no authentication, though, and `contributor` is just a string the caller supplies. I recommended documenting loopback-only use, or adding a token check later.
- **Gateway base URL is not checked for https.** `ONTOBRAIN_GATEWAY_BASE` and `ANTHROPIC_BASE_URL` go straight to `urlopen`. A plain `http` base would send the bearer token in clear text. The value comes from the operator's environment, not from a request, so it isn't remotely exploitable.

**Checks that came out clean:**
- **Token handling:** `CF_AIG_TOKEN` is read at call time, sent only in the `cf-aig-authorization` header, and redacted from error bodies, raw output and exception text. S5 is reported NOT RUN with no request sent.
- **Request input:** Bodies are capped at 1 MiB and rejected with 400 rather than repaired. No path, shell or query is built from request data.
- **Model output:** It goes through the same ontology validation as explicit triples. Bad output gives zero candidates.
- **Errors and dependencies:** Errors return a fixed message with no traceback. The change adds no dependencies.
{"model": "claude-sonnet-5-5"}
