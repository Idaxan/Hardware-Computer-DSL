"""Forty sourced records, active discovery, representative builds and live parity."""
import json
import os
from collections import Counter
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from hardware_dsl.parser import parse_program
from hardware_dsl.validation.property_types import validate_catalog_model
from hardware_dsl_ide.app import create_app
from hardware_dsl_ide.registry import ResourceRegistry
from hardware_dsl_ide.models import ValidateRequest
from hardware_dsl_ide.validation import validate

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/complete_desktop_v2'
SOURCE = (ROOT / 'ide/examples/complete-desktop.dsl').read_text()
COMPACT = {
    'amd-ryzen-7600': 'amd-ryzen-7700',
    'msi-mag-b650-tomahawk-wifi': 'msi-pro-b650m-a-wifi',
    'samsung-990-pro-1tb': 'samsung-980-pro-1tb',
    'msi-geforce-rtx-4060-ventus-2x-black-8g-oc': 'msi-radeon-rx-6600-mech-2x-8g',
    'corsair-cp-9020233': 'corsair-cp-9020262',
    'fractal-pop-air-rgb-black-tg': 'fractal-pop-mini-air-rgb-black-tg',
    'noctua-nh-u12s-redux': 'noctua-nh-u12s',
}
ROOMY = {
    'amd-ryzen-7600': 'amd-ryzen-9700x',
    'msi-mag-b650-tomahawk-wifi': 'msi-b650-gaming-plus-wifi',
    'samsung-990-pro-1tb': 'samsung-990-pro-2tb',
    'msi-geforce-rtx-4060-ventus-2x-black-8g-oc': 'msi-geforce-rtx-4060-ti-ventus-2x-black-8g-oc',
    'corsair-cp-9020233': 'corsair-cp-9020235',
    'fractal-pop-air-rgb-black-tg': 'fractal-pop-xl-air-rgb-black-tg',
    'noctua-nh-u12s-redux': 'noctua-nh-u12a',
}


def build(replacements):
    source = SOURCE
    for old, new in replacements.items():
        source = source.replace('"' + old + '"', '"' + new + '"')
    return source


def check(source=SOURCE, option='Standard16', catalog='complete-desktop-json'):
    registry = ResourceRegistry(ROOT / 'data/ide/backend.json')
    request = ValidateRequest(documentId='catalog-v2.dsl', documentVersion=1,
        source=source, computer='CompleteDesktop', catalogId=catalog,
        typeProfileId='complete-desktop-types', completionProfileId='real-desktop-v1',
        mode='complete', selections={'MemoryChoice': [option]})
    return validate(parse_program(source, source_id=request.document_id), request, registry)


def assert_passed(report):
    assert report['status'] == 'passed', report
    assert report['completion'].status == 'satisfied'
    assert len(report['instances']) == 8 and len(report['requirements']) == 15
    assert all(r['status'] == 'passed' for r in report['requirements'])


def test_five_per_category_required_facts_and_provenance():
    document = json.loads((DATA / 'catalog.json').read_text())
    evidence = json.loads((DATA / 'sources.json').read_text())['models']
    counts = Counter(m['category'] for m in document['models'])
    assert counts == dict.fromkeys(['CPU', 'Motherboard', 'RAM', 'SSD', 'GPU', 'PSU', 'Chassis', 'CPUCooler'], 5)
    registry = ResourceRegistry(ROOT / 'data/ide/backend.json')
    repo, schemas, units, _, revision = registry.load('complete-desktop-json', 'complete-desktop-types', None)
    assert revision == 'complete-desktop-v2'
    assert set(evidence) == {m['id'] for m in document['models']}
    for model in document['models']:
        assert not validate_catalog_model(repo.get_model(model['id']), schemas, units).has_errors
        source = evidence[model['id']]
        assert set(source['fields']) == set(model['specifications'])
        assert source['urls'] and all(url.startswith('https://') for url in source['urls'])
        assert source['checked_on'] == '2026-11-29' and source['notes']
    old = json.loads((ROOT / 'data/complete_desktop_v1/catalog.json').read_text())
    current = {m['id']: m for m in document['models']}
    for model in old['models']:
        assert all(current[model['id']]['specifications'][k] == v for k, v in model['specifications'].items())


def test_only_two_active_catalogs_and_five_browse_results_per_category():
    token = 'catalog-v2-test-only-token-1234567890123456'
    registry = ResourceRegistry(ROOT / 'data/ide/backend.json')
    with TestClient(create_app(token=token, registry=registry), headers={'X-DSL-Token': token}) as client:
        choices = client.get('/api/v1/capabilities').json()['validationOptions']['catalogs']
        assert {r['id'] for r in choices} == {'complete-desktop-json', 'complete-desktop-mongo'}
        assert {r['revision'] for r in choices} == {'complete-desktop-v2'}
        for category in ['CPU', 'Motherboard', 'RAM', 'SSD', 'GPU', 'PSU', 'Chassis', 'CPUCooler']:
            page = client.get('/api/v1/catalogs/complete-desktop-json/models', params={'category': category}).json()
            assert page['total'] == 5 and len(page['models']) == 5


@pytest.mark.parametrize('replacements', [{}, COMPACT, ROOMY], ids=['starter', 'compact', 'roomy'])
def test_representative_builds_with_every_starter_memory_choice(replacements):
    for option in ['Basic8', 'Standard16', 'Expanded32']:
        assert_passed(check(build(replacements), option))


@pytest.mark.parametrize('old,new,message', [
    ('msi-pro-b650m-a-wifi', 'msi-mag-b650-tomahawk-wifi', 'Motherboard does not fit'),
    ('corsair-cp-9020262', 'corsair-cp-9020233', 'PSU exceeds case length'),
])
def test_actual_catalog_mismatches_fail(old, new, message):
    report = check(build(COMPACT).replace(old, new))
    assert report['status'] == 'failed' and report['stage'] == 'constraints'
    assert any(r['status'] == 'failed' and r['message'] == message for r in report['requirements'])


@pytest.mark.skipif(os.environ.get('HARDWARE_DSL_TEST_LOCAL_CATALOG_V2') != '1', reason='Explicit local Mongo readback check')
def test_live_mongo_matches_json_and_validates(monkeypatch):
    monkeypatch.setenv('HARDWARE_DSL_MONGO_URI', 'mongodb://127.0.0.1:27017')
    registry = ResourceRegistry(ROOT / 'data/ide/backend.json')
    json_repo, ids, revision, digest = registry.catalog_index('complete-desktop-json')
    mongo_repo, mongo_ids, mongo_revision, mongo_digest = registry.catalog_index('complete-desktop-mongo')
    assert len(ids) == 40 and ids == mongo_ids
    assert revision == mongo_revision == 'complete-desktop-v2' and digest == mongo_digest
    for id in ids:
        assert json_repo.get_model(id) == mongo_repo.get_model(id)
    for replacements in [{}, COMPACT, ROOMY]:
        for option in ['Basic8', 'Standard16', 'Expanded32']:
            assert_passed(check(build(replacements), option, 'complete-desktop-mongo'))
