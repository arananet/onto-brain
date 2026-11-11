"""R2: the single JSON store file (memories, nodes, edges) with atomic, serialised writes."""

import contextlib
import json
import os
import tempfile
import threading
from datetime import datetime, timezone
from pathlib import Path

TOP_LEVEL_KEYS = ("memories", "nodes", "edges")

_locks = {}
_locks_guard = threading.Lock()


class StoreError(Exception):
    """The store file exists but is not a valid OntoBrain store."""


def utc_timestamp():
    """UTC ISO 8601 with second precision and a Z suffix."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def memory_id_for(index):
    """The memory id for the record at 1 based position index."""
    return "M-%04d" % index


def memory_number(memory_id):
    return int(memory_id[2:])


def empty_state():
    return {"memories": [], "nodes": {}, "edges": []}


def _lock_for(path):
    key = os.path.realpath(path)
    with _locks_guard:
        return _locks.setdefault(key, threading.RLock())


class Store:
    """The store at path. Constructing a Store never touches the disk."""

    def __init__(self, path):
        self.path = Path(path)
        self._lock = _lock_for(self.path)

    def read(self):
        """Return the current state; an absent file is the empty state."""
        with self._lock:
            return self._load()

    @contextlib.contextmanager
    def transaction(self):
        """Hold the lock across load, modify, write. Nothing is written if the body raises."""
        with self._lock:
            state = self._load()
            yield state
            self._write(state)

    def _load(self):
        if not self.path.exists():
            return empty_state()
        try:
            with open(self.path, encoding="utf-8") as fh:
                state = json.load(fh)
        except (ValueError, UnicodeDecodeError) as exc:
            raise StoreError("store file %s is not valid JSON: %s" % (self.path, exc)) from None
        if not isinstance(state, dict) or set(state) != set(TOP_LEVEL_KEYS):
            raise StoreError("store file %s must hold exactly the keys memories, nodes, edges" % self.path)
        if not (isinstance(state["memories"], list) and isinstance(state["nodes"], dict)
                and isinstance(state["edges"], list)):
            raise StoreError("store file %s has a collection of the wrong JSON type" % self.path)
        return state

    def _write(self, state):
        directory = self.path.parent
        directory.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=str(directory), prefix=".%s." % self.path.name, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(state, fh, indent=2, ensure_ascii=False)
                fh.write("\n")
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp, self.path)
        except BaseException:
            with contextlib.suppress(OSError):
                os.unlink(tmp)
            raise
