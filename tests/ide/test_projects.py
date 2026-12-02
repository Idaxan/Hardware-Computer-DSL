"""Portable project files preserve editable values, not authenticated session state."""
import copy
import json
import subprocess
from pathlib import Path

import pytest
from hardware_dsl.parser import parse_program
from test_authoring import NODE

pytestmark = pytest.mark.skipif(NODE is None, reason='Node required for project codec')
CODEC = Path(__file__).resolve().parents[2] / 'ide/frontend/project.js'
PROJECT = dict(format='hardware-dsl-project', version=1, draft=dict(
    modelType='Desktop', name='Editable 😀\ncomputer', components=[dict(
        category='CustomHardware', name='Main', properties=[
            dict(name='Label', type='string', value='quote " and newline\n', unit=''),
            dict(name='Power', type='number', value='+0001.2300', unit='W'),
            dict(name='Count', type='number', value='9007199254740993', unit=''),
        ])]))


def roundtrip(contents):
    script = "const p=require(process.argv[1]);const a=require(process.argv[2]);let s='';process.stdin.on('data',c=>s+=c);process.stdin.on('end',()=>{try{const d=p.decode(s);console.log(JSON.stringify({saved:p.encode(d),source:a.generate(d)}));}catch(e){console.log(JSON.stringify({error:e.message}));}});"
    result = subprocess.run([NODE, '-e', script, str(CODEC), str(CODEC.with_name('author.js'))],
                            input=contents, text=True, encoding='utf-8', capture_output=True, check=True, timeout=10)
    return json.loads(result.stdout)


def test_save_open_edit_save_preserves_exact_values():
    first = roundtrip(json.dumps(PROJECT))
    assert json.loads(first['saved']) == PROJECT
    second = roundtrip(first['saved'])
    assert first == second
    model = parse_program(first['source'], source_id='project.dsl').declarations[0]
    assert model.name.value == PROJECT['draft']['name']
    assert model.items[0].properties[1].value.lexeme == '+0001.2300'
    edited = json.loads(first['saved'])
    edited['draft']['components'][0]['name'] = 'Renamed'
    assert 'CustomHardware Renamed' in roundtrip(json.dumps(edited))['source']


@pytest.mark.parametrize('change', ['version', 'format', 'extra', 'token', 'nested', 'number', 'units', 'cr', 'array'])
def test_reject_unsupported_project_without_data_loss(change):
    project = copy.deepcopy(PROJECT)
    if change == 'version': project['version'] = 2
    if change == 'format': project['format'] = 'unknown'
    if change == 'extra': project['layout'] = {}
    if change == 'token': project['token'] = 'must not be saved'
    if change == 'nested': project['draft']['components'][0]['rules'] = []
    if change == 'number': project['draft']['components'][0]['properties'][1]['value'] = 1.23
    if change == 'units': project['draft']['components'][0]['properties'][0]['unit'] = 'W'
    if change == 'cr': project['draft']['name'] = 'Windows\r\nname'
    if change == 'array': project['draft']['components'] = {}
    assert 'error' in roundtrip(json.dumps(project))


def test_malformed_and_oversized_files_rejected():
    assert 'error' in roundtrip('{not JSON')
    assert 'error' in roundtrip('null')
    assert 'error' in roundtrip(' ' * 1048577)


def test_reopened_project_reaches_validation(monkeypatch):
    pytest.importorskip('fastapi')
    from fastapi.testclient import TestClient
    import hardware_dsl_ide.app as service
    monkeypatch.setattr(service, 'parse_program_bounded', parse_program)
    project = copy.deepcopy(PROJECT)
    project['draft']['components'] = [dict(category='CPU', name='RestoredCPU', properties=[
        dict(name='ModelRef', type='string', value='sample-cpu-a6', unit='')])]
    saved = roundtrip(json.dumps(project))['saved']
    reopened = roundtrip(saved)
    token = 'project-integration-test-token-1234567890'
    with TestClient(service.create_app(token=token), headers={'X-DSL-Token': token}) as client:
        result = client.post('/api/v1/validate', json=dict(
            documentId='reopened.dsl', documentVersion=1, source=reopened['source'],
            computer=project['draft']['name'], catalogId='starter-json', typeProfileId='starter-types')).json()
    assert result['status'] == 'passed'
    assert result['completion']['status'] == 'profile_missing'
    assert result['instances'][0]['name'] == 'RestoredCPU'


# Keep historical examples independent of the current IDE defaults.
pytestmark = [pytestmark, pytest.mark.usefixtures("legacy_resources")]
