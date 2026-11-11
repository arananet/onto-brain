"""R7: load data/seed.json through the R3 contribution path with contributor seed."""

import json

from .curation import check_triple, contribute_triple

SEED_CONTRIBUTOR = "seed"


class SeedError(Exception):
    """The seed file is unreadable or not a list of fact objects."""


def read_seed(seed_path):
    try:
        with open(seed_path, encoding="utf-8") as fh:
            data = json.load(fh)
    except OSError as exc:
        raise SeedError("cannot read seed file %s: %s" % (seed_path, exc.strerror or exc)) from None
    except (ValueError, UnicodeDecodeError) as exc:
        raise SeedError("seed file %s is not valid JSON: %s" % (seed_path, exc)) from None
    facts = data.get("facts") if isinstance(data, dict) else data
    if not isinstance(facts, list) or not all(isinstance(f, dict) for f in facts):
        raise SeedError("seed file %s must be a list of fact objects or {\"facts\": [...]}" % seed_path)
    # Check every fact before contributing any, so a bad file never half loads.
    for index, fact in enumerate(facts, start=1):
        try:
            check_triple(SEED_CONTRIBUTOR, fact)
        except ValueError as exc:
            raise SeedError("seed fact %d in %s: %s" % (index, seed_path, exc)) from None
    return facts


def load_seed(store, ontology, seed_path):
    """Contribute every seed fact in file order; return the R3 results. Repeat loads record duplicates."""
    return [contribute_triple(store, ontology, SEED_CONTRIBUTOR, dict(fact)) for fact in read_seed(seed_path)]
