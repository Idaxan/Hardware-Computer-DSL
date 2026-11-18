import ast as python_ast
from pathlib import Path
import pytest
from hardware_dsl.parser import DSLParseError, parse_program

ROOT = Path(__file__).resolve().parents[2]


def historical_cases():
    # Read only the literal case dictionary; do not execute the old parser here.
    module = python_ast.parse((ROOT / 'prototype/step36_grammar_probe.py').read_text(encoding='utf-8'))
    assignment = next(n for n in module.body if isinstance(n, python_ast.Assign)
                      and any(isinstance(t, python_ast.Name) and t.id == 'cases' for t in n.targets))
    return python_ast.literal_eval(assignment.value)


@pytest.mark.parametrize("source,accepted", historical_cases().values(), ids=historical_cases().keys())
def test_historical_sources_against_production(source, accepted):
    if accepted:
        parse_program(source, source_id="historical-reference")
    else:
        with pytest.raises(DSLParseError):
            parse_program(source, source_id="historical-reference")


@pytest.mark.parametrize("source", [
    '', 'Desktop "D" {}', 'Laptop "L" {}', 'Server "S" {}', 'Ruleset R {}',
    'Desktop "D" { FutureAccelerator Main { CustomMetric: 4 } }',
    'Desktop "D" { Config G { minSelections: 1 A {} maxSelections: 2 B {} } }',
    'Desktop "D" { CPU Main { A: [] B: {} C: [true, null, {K: [1,2]}] } }',
])
def test_valid_structures(source):
    parse_program(source, source_id="valid")


@pytest.mark.parametrize("source", [
    'Desktop "D" { CPU Main { A: [1 2] } }',
    'Desktop "D" { CPU Main { A: [1,] } }',
    'Desktop "D" { CPU Main { A: {K: 1,} } }',
    'Desktop "D" { CPU Main { A: 1, B: 2 } }',
    'Desktop "D" { CPU Main { CPU Nested {} } }',
    'Desktop "D" { Config G { A { Config Nested {} } } }',
    'Ruleset R { apply Other }',
    'Ruleset R { require Main else "x" }',
    'Ruleset R { require Main. else "x" }',
    'Ruleset R { require Main..X else "x" }',
    'Ruleset R { require {K: 1} else "x" }',
    'Ruleset R { require [1+2] else "x" }',
])
def test_invalid_structures(source):
    with pytest.raises(DSLParseError):
        parse_program(source, source_id="invalid")


@pytest.mark.parametrize("source", [
    'Desktop "D" { UnknownCategory A { X: 1 UnknownUnit X: 2 } }',
    'Desktop "D" { CPU A {} CPU A {} Config G {} Config G {} } Desktop "D" {}',
    'Desktop "D" { Config G { minSelections: 9 maxSelections: 0 A {ModelRef: "missing" Quantity: -1 Category: "CPU" Specifications: {}} } }',
    'Ruleset R {} Ruleset R {}',
    'Desktop "D" { Constraints { apply Missing require 1 / 0 else "x" require 1 W + 2 GB else "x" } }',
    'Server "Incomplete" {}',
])
def test_semantic_invalidity_is_not_parser_rejection(source):
    parse_program(source, source_id="semantic-later")


@pytest.mark.parametrize("depth", [1, 5, 30])
def test_bounded_nesting(depth):
    source = 'Desktop "D" { CPU A { X: ' + '[' * depth + '0' + ']' * depth + ' } }'
    parse_program(source, source_id="nested")
