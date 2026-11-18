"""Installed-package smoke tests and the unchanged historical syntax probe."""

import importlib
from pathlib import Path
import runpy
import tomllib

import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("module", [
    "ast.nodes", "source", "parser", "lexer", "catalog", "domain",
    "validation", "configuration", "constraints", "cli",
])
def test_packages_import(module):
    imported = importlib.import_module(f"hardware_dsl.{module}")
    assert Path(imported.__file__).is_relative_to(ROOT / "src")


def test_pinned_development_dependencies_match_project():
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    pins = {line.strip() for line in (ROOT / "requirements-dev.txt").read_text().splitlines() if line.strip()}
    assert pins == set(project["project"]["dependencies"]
                       + project["project"]["optional-dependencies"]["dev"]
                       + project["build-system"]["requires"])


def test_historical_probe_reference(capsys):
    # The probe does not exit nonzero on a mismatch: inspect its result too.
    result = runpy.run_path(str(ROOT / "prototype" / "step36_grammar_probe.py"))
    assert len(result["cases"]) == 21
    assert result["fails"] == []
    assert "TOTAL: 21 cases; 21 matched; 0 mismatched" in capsys.readouterr().out
