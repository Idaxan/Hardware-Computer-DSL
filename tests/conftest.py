"""Production parser helpers; no domain fixtures or path injection."""
import pytest
from hardware_dsl.parser import parse_program


@pytest.fixture
def properties():
    def parse(body):
        return parse_program('Desktop "D" { CPU Main { ' + body + ' } }',
                             source_id="test.dsl").declarations[0].items[0].properties
    return parse


@pytest.fixture
def expression():
    def parse(text):
        return parse_program('Ruleset R { require ' + text + ' else "failed" }',
                             source_id="test.dsl").declarations[0].requirements[0].expression
    return parse
