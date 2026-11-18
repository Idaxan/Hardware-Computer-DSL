import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from hardware_dsl.cli.main import main

ROOT = Path(__file__).resolve().parents[2]
STARTER = ROOT / 'data/starter'


def invoke(capsys, *args):
    code = main([*map(str, args), '--parser', 'in-process', '--format', 'json'])
    return code, json.loads(capsys.readouterr().out)


def validate(capsys, source=None, *extra):
    return invoke(capsys, 'validate', source or STARTER / 'desktop.dsl',
                  '--catalog', STARTER / 'catalog.json', '--types', STARTER / 'types.json',
                  '--computer', 'Starter', *extra)


def test_parse_ast_decimal_and_span(tmp_path, capsys):
    source = tmp_path / 'sample.dsl'
    source.write_text('Desktop "D" { CPU Main { Price: 1.25 } }')
    code, result = invoke(capsys, 'parse', source)
    number = result['ast']['declarations'][0]['items'][0]['properties'][0]['value']
    assert code == 0 and number['value'] == {'decimal': '1.25'}
    assert number['node_type'] == 'NumberLiteral'
    assert number['span']['source_id'] == str(source)


def test_starter_draft(capsys):
    code, result = validate(capsys)
    assert code == 0 and result['mode'] == 'draft'
    assert result['completion']['status'] == 'profile_missing'
    assert len(result['instances']) == 9
    assert len(result['requirements']) == 8
    assert all(r['status'] == 'passed' for r in result['requirements'])


@pytest.mark.parametrize('profile,expected', [('illustrative-desktop', 0), ('illustrative-laptop', 1)])
def test_complete_profiles(capsys, profile, expected):
    code, result = validate(capsys, None, '--mode', 'complete', '--completion-profiles',
                            ROOT / 'tests/fixtures/configuration/illustrative_completion_profiles.json', '--profile', profile)
    assert code == expected
    if code == 0:
        assert result['completion']['status'] == 'satisfied'
    else:
        assert result['stage'] == 'configuration'


def test_complete_requires_profile(capsys):
    code, result = validate(capsys, None, '--mode', 'complete')
    assert code == 1 and result['stage'] == 'configuration'


@pytest.mark.parametrize('body,stage,code', [
    ('Desktop', 'parse', 1),
    ('Desktop "Starter" { CPU C { ModelRef: "missing" } }', 'resolution', 1),
    ('Desktop "Starter" { CPU C { CoreCount: "six" } }', 'typing', 1),
    ('Desktop "Other" {}', 'configuration', 1),
    ('Desktop "Starter" { Constraints { require false else "deliberate failure" } }', 'constraints', 1),
    ('Desktop "Starter" { Constraints { require 1 / 0 > 0 else "not a false result" } }', 'constraints', 1),
])
def test_pipeline_failures(tmp_path, capsys, body, stage, code):
    source = tmp_path / 'invalid.dsl'; source.write_text(body)
    actual, result = validate(capsys, source)
    assert actual == code and result['stage'] == stage
    if stage == 'parse':
        assert result['diagnostics'][0]['span']['start']['line'] == 1
    if 'require false' in body:
        assert result['requirements'][0]['message'] == 'deliberate failure'
        assert result['requirements'][0]['status'] == 'failed'
        assert not result['diagnostics']
    if '1 / 0' in body:
        assert result['requirements'][0]['status'] == 'error'
        assert result['requirements'][0]['message'] is None


@pytest.mark.parametrize('selection,expected', [
    ('{"Choice":["One"]}', 0), ('{"Choice":["Missing"]}', 1),
    ('{"Choice":"One"}', 2), ('{"Choice":[],"Choice":[]}', 2), ('{"Choice":NaN}', 2),
])
def test_selections(tmp_path, capsys, selection, expected):
    source = tmp_path / 'options.dsl'
    source.write_text('Desktop "Starter" { Config Choice { minSelections: 1 maxSelections: 1 One { ModelRef: "sample-cpu-a6" } } }')
    choices = tmp_path / 'choices.json'; choices.write_text(selection)
    code, result = validate(capsys, source, '--selections', choices)
    assert code == expected
    if code == 0:
        assert result['selected'] == [{'group': 'Choice', 'option': 'One'}]


def test_input_failures(tmp_path, capsys):
    code, result = invoke(capsys, 'parse', tmp_path / 'missing.dsl')
    assert code == 2 and result['stage'] == 'input'
    source = tmp_path / 'bad.dsl'; source.write_bytes(b'\xff')
    assert invoke(capsys, 'parse', source)[0] == 2
    catalog = tmp_path / 'bad.json'; catalog.write_text('{}')
    code, result = invoke(capsys, 'validate', STARTER / 'desktop.dsl', '--catalog', catalog,
                          '--types', STARTER / 'types.json', '--computer', 'Starter')
    assert code == 2 and result['diagnostics'][0]['code'] == 'CATALOG_SHAPE'


def test_mongo_uri_not_echoed(capsys, monkeypatch):
    monkeypatch.setenv('CLI_TEST_URI', 'not-a-valid-scheme://secret-user:secret-password@host')
    code, result = invoke(capsys, 'validate', STARTER / 'desktop.dsl', '--mongo-revision', 'test',
                          '--mongo-uri-env', 'CLI_TEST_URI', '--types', STARTER / 'types.json', '--computer', 'Starter')
    assert code == 2
    assert 'secret-' not in json.dumps(result)


def test_usage_and_text_summary(capsys):
    with pytest.raises(SystemExit) as exc:
        main(['validate', str(STARTER / 'desktop.dsl')])
    assert exc.value.code == 2
    capsys.readouterr()
    code = main(['validate', str(STARTER / 'desktop.dsl'), '--catalog', str(STARTER / 'catalog.json'),
                 '--types', str(STARTER / 'types.json'), '--computer', 'Starter', '--parser', 'in-process'])
    output = capsys.readouterr().out
    assert code == 0 and 'Mode: draft; completion: profile_missing' in output


def test_module_invocation():
    result = subprocess.run([sys.executable, '-m', 'hardware_dsl', 'parse', str(STARTER / 'desktop.dsl'),
                             '--parser', 'in-process', '--format', 'json'], capture_output=True, text=True, timeout=20)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)['ast']['node_type'] == 'Program'


@pytest.mark.skipif(os.name != 'nt', reason='Windows bounded parser service')
def test_default_bounded_and_size(tmp_path, capsys):
    assert main(['parse', str(STARTER / 'desktop.dsl'), '--format', 'json']) == 0
    assert json.loads(capsys.readouterr().out)['parser'] == 'bounded'
    source = tmp_path / 'large.dsl'; source.write_bytes(b' ' * 131073)
    assert main(['parse', str(source), '--format', 'json']) == 2
    assert json.loads(capsys.readouterr().out)['diagnostics'][0]['code'] == 'RESOURCE_SOURCE_BYTES'
