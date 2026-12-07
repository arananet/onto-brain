"""S8 a to d: layout, standard library only, no dashes, server CLI. Plus the S5 harness offline."""

import ast
import os
import subprocess
import sys
import unittest

from ob_helpers import DATA, ONTOLOGY_PATH, REPO, SEED_PATH, SRC, TESTS_DIR
from stub_gateway import StubGateway

MODULES = ["__init__", "ontology", "store", "curation", "extraction", "queries", "server", "seed"]
DASHES = ("\u2014", "\u2013")


def py_files(root):
    return sorted(p for p in root.rglob("*.py") if "__pycache__" not in p.parts)


def clean_env(**extra):
    e = {k: v for k, v in os.environ.items()
         if k not in ("CF_AIG_TOKEN", "ONTOBRAIN_GATEWAY_BASE", "ANTHROPIC_BASE_URL", "ONTOBRAIN_EXTRACTOR_MODEL")}
    e.update(extra)
    return e


class S8LayoutTest(unittest.TestCase):
    def test_S8a_modules_and_data_files_exist(self):
        for name in MODULES:
            self.assertTrue((SRC / "onto_brain" / (name + ".py")).is_file(), name)
        self.assertTrue(ONTOLOGY_PATH.is_file())
        self.assertTrue(SEED_PATH.is_file())
        for name in MODULES[1:]:
            self.assertTrue((TESTS_DIR / ("test_%s.py" % name)).is_file(), "tests mirror " + name)

    def test_S8b_imports_are_stdlib_or_project(self):
        files = py_files(SRC) + py_files(TESTS_DIR)
        self.assertTrue(py_files(SRC), "src/ holds Python modules")
        helpers = {p.stem for p in TESTS_DIR.glob("*.py")}
        allowed = set(sys.stdlib_module_names) | {"onto_brain"} | helpers
        for path in files:
            tree = ast.parse(path.read_text(encoding="utf-8"), str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    names = [node.module]
                else:
                    continue
                for name in names:
                    self.assertIn(name.split(".")[0], allowed, "%s imports %s" % (path.relative_to(REPO), name))

    def test_S8c_no_em_or_en_dash(self):
        files = [REPO / "README.md"]
        for root in (SRC, TESTS_DIR, DATA):
            self.assertTrue(root.is_dir(), root)
            files += [p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
        for path in files:
            text = path.read_text(encoding="utf-8")
            for dash in DASHES:
                self.assertNotIn(dash, text, str(path.relative_to(REPO)))

    def test_S8d_server_help_names_default_port(self):
        proc = subprocess.run([sys.executable, "-m", "onto_brain.server", "--help"], cwd=str(REPO),
                              env=clean_env(PYTHONPATH=str(SRC)), capture_output=True, text=True, timeout=30)
        self.assertEqual(proc.returncode, 0, proc.stderr[-500:])
        self.assertIn("8765", proc.stdout)


class S5HarnessOfflineTest(unittest.TestCase):
    """S5 c offline: the live check reports NOT RUN with evidence and never leaks the token."""

    script = str(TESTS_DIR / "live_s5_check.py")

    def run_check(self, env):
        return subprocess.run([sys.executable, self.script], cwd=str(REPO), env=env,
                              capture_output=True, text=True, timeout=60)

    def test_S5c_missing_token_reports_not_run(self):
        proc = self.run_check(clean_env())
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("NOT RUN", proc.stdout)
        self.assertIn("CF_AIG_TOKEN", proc.stdout)
        self.assertIn("@cf/meta/llama-3.2-3b-instruct", proc.stdout)

    def test_S5c_non_200_probe_reports_status_and_excerpt_without_token(self):
        token = "s5-offline-token-91d2"
        with StubGateway() as stub:
            stub.mode, stub.status = "status", 401
            proc = self.run_check(clean_env(CF_AIG_TOKEN=token, ONTOBRAIN_GATEWAY_BASE=stub.base))
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertIn("probe HTTP status: 401", proc.stdout)
        self.assertIn("NOT RUN", proc.stdout)
        self.assertIn("stub failure", proc.stdout)
        self.assertNotIn(token, proc.stdout + proc.stderr)
        self.assertEqual(stub.requests[0]["body"]["model"], "@cf/meta/llama-3.2-3b-instruct")
        self.assertEqual(stub.requests[0]["path"], "/workers-ai/v1/chat/completions")
