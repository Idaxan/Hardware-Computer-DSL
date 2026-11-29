"""Test the actual browser emitter against the authoritative Python parser."""
import json
from pathlib import Path
import shutil
import subprocess

import pytest

from hardware_dsl.parser import parse_program
from hardware_dsl.lexer.tokens import KEYWORDS

NODE = shutil.which('node')
pytestmark = pytest.mark.skipif(NODE is None, reason='Node is required to check the browser emitter')
EMITTER = Path(__file__).resolve().parents[2] / 'ide/frontend/author.js'


def emit(draft):
    script = "const a=require(process.argv[1]);let s='';process.stdin.on('data',c=>s+=c);process.stdin.on('end',()=>{try{console.log(JSON.stringify({source:a.generate(JSON.parse(s))}));}catch(e){console.log(JSON.stringify({error:e.message}));}});"
    result = subprocess.run([NODE, '-e', script, str(EMITTER)], input=json.dumps(draft),
                            text=True, encoding='utf-8', capture_output=True, check=True, timeout=10)
    return json.loads(result.stdout)


def draft(properties=(), category='QuantumAccelerator', name='Main', model_type='Desktop'):
    return dict(modelType=model_type, name='Computer "quoted" \\ 😀\n', components=[
        dict(category=category, name=name, properties=list(properties))])


@pytest.mark.parametrize('model_type', ['Desktop', 'Laptop', 'Server'])
def test_generated_source_preserves_values(model_type):
    data = draft([
        dict(name='Label', type='string', value='" } // not syntax\n\t\\ 😀'),
        dict(name='Count', type='number', value='9007199254740993'),
        dict(name='Power', type='number', value='-0001.2300', unit='W'),
        dict(name='Enabled', type='boolean', value='false'),
        dict(name='Optional', type='null', value=''),
    ], model_type=model_type)
    source = emit(data)['source']
    assert emit(data)['source'] == source
    model = parse_program(source, source_id='generated.dsl').declarations[0]
    assert model.name.value == data['name'] and model.model_type == model_type
    component = model.items[0]
    assert component.category.text == 'QuantumAccelerator'
    values = [p.value for p in component.properties]
    assert values[0].value == data['components'][0]['properties'][0]['value']
    assert values[1].value == 9007199254740993
    assert values[2].lexeme == '-0001.2300' and values[2].unit.text == 'W'
    assert values[3].value is False


@pytest.mark.parametrize('keyword', list(KEYWORDS))
def test_reserved_identifiers_rejected(keyword):
    assert 'error' in emit(draft(category=keyword))


@pytest.mark.parametrize('value', ['1e3', '.5', '5.', '1 W }', 'NaN', '--1'])
def test_bad_numbers_cannot_inject_source(value):
    assert 'error' in emit(draft([dict(name='Power', type='number', value=value)]))


def test_duplicates_bad_identifiers_and_resource_limit():
    data = draft()
    data['components'] *= 2
    assert 'Duplicate component' in emit(data)['error']
    prop = dict(name='Quantity', type='number', value='2')
    assert 'Duplicate property' in emit(draft([prop, prop]))['error']
    assert 'error' in emit(draft(name='X } CPU Evil {'))
    assert 'error' in emit(draft([dict(name='Label', type='string', value='x' * 131072)]))
    assert 'error' in emit(draft([dict(name='Label', type='string', value='\ud800')]))


def test_catalog_reference_is_a_string_not_a_resolved_product():
    source = emit(draft([dict(name='ModelRef', type='string', value='sample-cpu-a6')], category='CPU'))['source']
    component = parse_program(source, source_id='catalog.dsl').declarations[0].items[0]
    assert component.properties[0].value.value == 'sample-cpu-a6'
