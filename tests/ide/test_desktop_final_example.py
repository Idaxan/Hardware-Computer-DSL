"""Portable Desktop Final example, choices and representative invalid selections."""
import copy
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from hardware_dsl.parser import parse_program
from hardware_dsl_ide.app import create_app
from hardware_dsl_ide.models import ValidateRequest
from hardware_dsl_ide.registry import ResourceRegistry
from hardware_dsl_ide.validation import validate
from test_projects import roundtrip

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / 'ide/examples'
PROJECT = json.loads((EXAMPLES / 'desktop-final.hardware-project.json').read_text())
REQUEST = json.loads((EXAMPLES / 'desktop-final.validate-request.json').read_text())
CHOICES = [(g['name'], o['name']) for g in PROJECT['draft']['groups'] for o in g['options']]


@pytest.fixture(scope='module')
def context():
    return parse_program(REQUEST['source'], source_id=REQUEST['documentId']), ResourceRegistry(ROOT / 'data/ide/backend.json')


def check(context, changes):
    request = copy.deepcopy(REQUEST)
    request['selections'].update(changes)
    return validate(context[0], ValidateRequest(**request), context[1])


def test_project_roundtrip_and_default_http_validation():
    result = roundtrip(json.dumps(PROJECT))
    assert json.loads(result['saved']) == PROJECT
    assert result['source'] == REQUEST['source'] == (EXAMPLES / 'desktop-final.dsl').read_text()
    assert len(CHOICES) == 40
    catalog = json.loads((ROOT / 'data/complete_desktop_v2/catalog.json').read_text())
    assert {c['modelRef'] for g in PROJECT['draft']['groups'] for o in g['options'] for c in o['components']} == {m['id'] for m in catalog['models']}
    token = 'desktop-final-example-test-token-1234567890'
    with TestClient(create_app(token=token, registry=ResourceRegistry(ROOT / 'data/ide/backend.json')), headers={'X-DSL-Token': token}) as client:
        response = client.post('/api/v1/validate', json=REQUEST)
        assert response.status_code == 200, response.text
        report = response.json()
        assert report['status'] == 'passed', report
        assert report['completion']['status'] == 'satisfied'


@pytest.mark.parametrize('group,option', CHOICES)
def test_each_option_against_default_build(context, group, option):
    report = check(context, {group: [option]})
    assert report['status'] == 'passed', report
    assert report['completion'].status == 'satisfied'
    assert len(report['instances']) == 8
    assert len(report['requirements']) == 15
    assert all(r['status'] == 'passed' for r in report['requirements'])


@pytest.mark.parametrize('changes,message', [
    ({'CaseChoice': ['PopMiniAir'], 'MotherboardChoice': ['B650_Tomahawk']}, 'Motherboard does not fit'),
    ({'CaseChoice': ['PopMiniAir'], 'PowerSupplyChoice': ['RM650']}, 'PSU exceeds case length'),
])
def test_incompatible_combinations_are_rejected(context, changes, message):
    report = check(context, changes)
    assert report['status'] == 'failed'
    assert any(r['status'] == 'failed' and r['message'] == message for r in report['requirements'])


def test_required_group_cannot_be_empty(context):
    report = check(context, {'ProcessorChoice': []})
    assert report['status'] == 'failed' and report['stage'] == 'configuration'
