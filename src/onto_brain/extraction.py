"""R5: the extractor interface and WorkersAIExtractor (Cloudflare Workers AI via the AI Gateway).

An extractor is any callable taking text and returning an ExtractionResult.
Extraction never invents a triple and nothing raises out of WorkersAIExtractor:
every failure is zero candidates plus one error code.
"""

import http.client
import json
import os
import urllib.error
import urllib.request
from dataclasses import dataclass, field

DEFAULT_MODEL = "@cf/meta/llama-3.2-3b-instruct"
ROUTE = "/workers-ai/v1/chat/completions"
TIMEOUT_SECONDS = 30
CANDIDATE_KEYS = ("subject", "relation", "object", "subject_type", "object_type")
ERROR_BODY_LIMIT = 2000
# The gateway's edge rejects urllib's default "Python-urllib/x.y" agent with
# 403 "error code: 1010" (observed in the wo-gh-1 S5 preflight), so name ourselves.
USER_AGENT = "onto-brain/1"

GATEWAY_NOT_CONFIGURED = "GATEWAY_NOT_CONFIGURED"
TOKEN_MISSING = "TOKEN_MISSING"
CALL_FAILED = "CALL_FAILED"
HTTP_ERROR = "HTTP_ERROR"
NON_JSON_OUTPUT = "NON_JSON_OUTPUT"


@dataclass
class ExtractionResult:
    model: str
    raw_output: object
    candidates: list = field(default_factory=list)
    extraction_error: object = None
    dropped: int = 0
    http_status: object = None


def resolve_gateway_base():
    """ONTOBRAIN_GATEWAY_BASE, else ANTHROPIC_BASE_URL with its trailing /anthropic removed, else None."""
    explicit = os.environ.get("ONTOBRAIN_GATEWAY_BASE", "").strip().rstrip("/")
    if explicit:
        return explicit
    anthropic = os.environ.get("ANTHROPIC_BASE_URL", "").strip().rstrip("/")
    if anthropic.endswith("/anthropic"):
        return anthropic[: -len("/anthropic")] or None
    return None


def build_prompt(ontology, text):
    lines = ["Extract facts from the text below as triples that fit this ontology.",
             "Entity types: %s." % ", ".join(ontology.entity_types),
             "Relations (subject types -> object types):"]
    for rel in ontology.relations.values():
        lines.append("- %s: %s -> %s" % (rel.name, " or ".join(rel.subject_types), " or ".join(rel.object_types)))
    lines += ["Reply with only a JSON list of objects with the keys subject, relation, object, "
              "subject_type, object_type. No prose. Reply [] when no fact fits.",
              "Text:", text]
    return "\n".join(lines)


def strip_fence(content):
    """Trim whitespace and at most one surrounding markdown code fence."""
    content = content.strip()
    if content.startswith("```") and content.endswith("```") and len(content) >= 6:
        inner = content[3:-3]
        first_newline = inner.find("\n")
        # Drop an info string such as "json" on the opening fence line.
        if first_newline != -1 and inner[:first_newline].strip().isalnum():
            inner = inner[first_newline + 1:]
        content = inner.strip()
    return content


def parse_candidates(content):
    """Return (candidates, dropped) or None when content is not a JSON list."""
    try:
        parsed = json.loads(strip_fence(content))
    except ValueError:
        return None
    if not isinstance(parsed, list):
        return None
    candidates, dropped = [], 0
    for item in parsed:
        if isinstance(item, dict) and all(isinstance(item.get(k), str) and item[k] for k in CANDIDATE_KEYS):
            candidates.append({k: item[k] for k in CANDIDATE_KEYS})
        else:
            dropped += 1
    return candidates, dropped


def _redact(text, token, limit=None):
    """Remove the token from text; error bodies are also cut to limit characters."""
    text = text if isinstance(text, str) else str(text)
    if token:
        text = text.replace(token, "[REDACTED]")
    return text if limit is None else text[:limit]


class WorkersAIExtractor:
    """Calls the workers-ai route of the AI Gateway. Reads its environment at call time."""

    def __init__(self, ontology, timeout=TIMEOUT_SECONDS):
        self.ontology = ontology
        self.timeout = timeout

    def __call__(self, text):
        model = os.environ.get("ONTOBRAIN_EXTRACTOR_MODEL", "").strip() or DEFAULT_MODEL
        base = resolve_gateway_base()
        if base is None:
            return ExtractionResult(model, None, [], GATEWAY_NOT_CONFIGURED)
        token = os.environ.get("CF_AIG_TOKEN", "")
        if not token:
            return ExtractionResult(model, None, [], TOKEN_MISSING)

        body = {"model": model, "temperature": 0, "max_tokens": 1024,
                "messages": [{"role": "user", "content": build_prompt(self.ontology, text)}]}
        request = urllib.request.Request(base + ROUTE, data=json.dumps(body).encode("utf-8"), method="POST")
        request.add_header("Content-Type", "application/json")
        request.add_header("cf-aig-authorization", "Bearer " + token)
        request.add_header("User-Agent", USER_AGENT)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                status = response.status
                payload = response.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as err:
            try:
                excerpt = err.read().decode("utf-8", "replace")
            except (OSError, http.client.HTTPException):
                excerpt = ""
            return ExtractionResult(model, _redact(excerpt, token, ERROR_BODY_LIMIT), [], HTTP_ERROR, http_status=err.code)
        except (OSError, http.client.HTTPException, ValueError) as exc:
            return ExtractionResult(model, _redact("%s: %s" % (type(exc).__name__, exc), token, ERROR_BODY_LIMIT), [], CALL_FAILED)
        if status != 200:
            return ExtractionResult(model, _redact(payload, token, ERROR_BODY_LIMIT), [], HTTP_ERROR, http_status=status)

        content = self._message_content(payload)
        if content is None:
            return ExtractionResult(model, _redact(payload, token, ERROR_BODY_LIMIT), [], NON_JSON_OUTPUT, http_status=status)
        content = _redact(content, token)
        parsed = parse_candidates(content)
        if parsed is None:
            return ExtractionResult(model, content, [], NON_JSON_OUTPUT, http_status=status)
        candidates, dropped = parsed
        return ExtractionResult(model, content, candidates, None, dropped=dropped, http_status=status)

    @staticmethod
    def _message_content(payload):
        """The first choice's message content as text, or None when the answer has no such field."""
        try:
            content = json.loads(payload)["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError, TypeError):
            return None
        if isinstance(content, str):
            return content
        if isinstance(content, (list, dict)):
            return json.dumps(content)
        return None
