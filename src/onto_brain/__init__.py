"""OntoBrain: an ontology curated graph memory for agents (standard library only)."""

from pathlib import Path

__all__ = ["DATA_DIR", "DEFAULT_ONTOLOGY_PATH", "DEFAULT_SEED_PATH"]

# Data files live in data/ at the repository root (R8), two levels above this package.
DATA_DIR = Path(__file__).resolve().parents[2] / "data"
DEFAULT_ONTOLOGY_PATH = DATA_DIR / "ontology.json"
DEFAULT_SEED_PATH = DATA_DIR / "seed.json"
