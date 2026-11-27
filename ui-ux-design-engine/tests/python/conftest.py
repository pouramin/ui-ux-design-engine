import json
import os
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPTS = os.path.join(ROOT, "scripts")
FIXTURES = os.path.join(ROOT, "tests", "fixtures")
sys.path.insert(0, SCRIPTS)


def run_tool(name, *args, cwd=None):
    """Run a Python tool; return (exit_code, stdout, stderr)."""
    proc = subprocess.run([sys.executable, os.path.join(SCRIPTS, name), *map(str, args)],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd, timeout=120)
    return proc.returncode, proc.stdout, proc.stderr


def run_json(name, *args, cwd=None):
    code, out, err = run_tool(name, *args, "--json", cwd=cwd)
    assert out.strip(), f"no output; stderr: {err}"
    return code, json.loads(out)


@pytest.fixture
def fixture_path():
    return lambda *p: os.path.join(FIXTURES, *p)
