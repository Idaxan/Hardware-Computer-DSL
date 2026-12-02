"""Versioned editor groups -> real JS emitter -> Python materialization."""
import copy
import json
import subprocess
from pathlib import Path

import pytest
from test_projects import roundtrip
from test_authoring import NODE
from hardware_dsl.parser import parse_program

pytestmark = pytest.mark.skipif(NODE is None, reason='Node required for editor integration')
ROOT = Path(__file__).resolve().parents[2]


def project():
    return json.loads((ROOT/'ide/examples/configurable.hardware-project.json').read_text())


def test_configuration_project_roundtrip_and_ast():
    original = project()
    first = roundtrip(json.dumps(original))
    assert json.loads(first['saved']) == original
    assert roundtrip(first['saved']) == first
    model = parse_program(first['source'], source_id='config.dsl').declarations[0]
    assert model.items[-1].name.text == 'MemoryChoice'
    assert 'Quantity: 2' in first['source'] and 'InstancePrefix: "RAM"' in first['source']


@pytest.mark.parametrize('bad', ['unknown','duplicate','reserved','zero','fraction','bounds','empty','surrogate','cr'])
def test_reject_malformed_configuration_projects(bad):
    p = project(); group = p['draft']['groups'][0]; entry = group['options'][0]['components'][0]
    if bad == 'unknown': entry['credentials'] = 'not allowed'
    if bad == 'duplicate': group['options'][1]['name'] = group['options'][0]['name']
    if bad == 'reserved': group['name'] = 'Config'
    if bad == 'zero': entry['quantity'] = '0'
    if bad == 'fraction': entry['quantity'] = '1.5'
    if bad == 'bounds': group['maxSelections'] = '3'
    if bad == 'empty': group['options'][0]['components'] = []
    if bad == 'surrogate': entry['modelRef'] = '\ud800'
    if bad == 'cr': entry['modelRef'] = 'a\rb'
    assert 'error' in roundtrip(json.dumps(p))


def test_selections_bundles_quantities_and_collisions(monkeypatch):
    from fastapi.testclient import TestClient
    import hardware_dsl_ide.app as service
    monkeypatch.setattr(service, 'parse_program_bounded', parse_program)
    p = project(); source = roundtrip(json.dumps(p))['source']
    token = 'configuration-authoring-test-token-123456789'
    request = dict(documentId='groups.dsl',documentVersion=1,source=source,
                   computer=p['draft']['name'],catalogId='real-json',typeProfileId='real-types')
    with TestClient(service.create_app(token=token),headers={'X-DSL-Token':token}) as client:
        def validate(selections, **changes):
            return client.post('/api/v1/validate',json={**request,'selections':selections,**changes}).json()
        base = validate({'MemoryChoice':['Basic']})
        assert base['status'] == 'passed', base
        assert len(base['instances']) == 3
        upgrade = validate({'MemoryChoice':['Upgrade']})
        assert upgrade['status'] == 'passed', upgrade
        assert [i['name'] for i in upgrade['instances']] == ['MainCPU','Board','RAM_1','RAM_2','Disk_1']
        assert validate({})['status'] == 'failed'
        assert validate({'MemoryChoice':['Basic','Upgrade']})['status'] == 'failed'
        optional = copy.deepcopy(p)
        optional['draft']['groups'][0]['minSelections'] = '0'
        result = validate({},source=roundtrip(json.dumps(optional))['source'])
        assert result['status'] == 'passed' and len(result['instances']) == 2
        # Duplicate active prefixes are a semantic error, not a generator restriction.
        collision = copy.deepcopy(p)
        collision['draft']['groups'][0]['options'][1]['components'][1]['instancePrefix'] = 'RAM'
        result = validate({'MemoryChoice':['Upgrade']},source=roundtrip(json.dumps(collision))['source'])
        assert result['status'] == 'failed' and result['stage'] == 'configuration'


def test_empty_groups_save_as_version_one():
    p = project(); p['draft']['groups'] = []
    saved = json.loads(roundtrip(json.dumps(p))['saved'])
    assert saved['version'] == 1 and 'groups' not in saved['draft']


def test_configuration_ui_handlers_and_pending_edit_guards():
    subprocess.run([NODE,str(Path(__file__).with_name('config_ui_smoke.cjs')),
                    str(ROOT/'ide/frontend/config-ui.js'),str(ROOT/'ide/frontend/author.js')],
                   check=True,capture_output=True,text=True,timeout=10)


# Keep historical examples independent of the current IDE defaults.
pytestmark = [pytestmark, pytest.mark.usefixtures("legacy_resources")]
