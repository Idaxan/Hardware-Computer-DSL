"""Historical workflows use their archived resource allowlist explicitly."""
from pathlib import Path
import pytest


@pytest.fixture
def legacy_resources(monkeypatch):
    path = Path(__file__).resolve().parents[2] / 'data/ide/archive/backend.json'
    monkeypatch.setenv('HARDWARE_DSL_IDE_CONFIG', str(path))
