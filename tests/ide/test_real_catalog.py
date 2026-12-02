"""Curated data and its existing IDE/project boundaries; no network required."""
import json
import subprocess
from collections import Counter
from pathlib import Path
from unittest.mock import Mock, MagicMock

import pytest
from fastapi.testclient import TestClient
import hardware_dsl_ide.app as service
from hardware_dsl.parser import parse_program
from hardware_dsl_ide.seed_real_catalog import publish, REVISION
from test_authoring import NODE

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/real_hardware'
TOKEN = 'real-catalog-test-token-only-1234567890'


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(service, 'parse_program_bounded', parse_program)
    with TestClient(service.create_app(token=TOKEN), headers={'X-DSL-Token': TOKEN}) as client:
        yield client


def request(source):
    return dict(documentId='real.dsl', documentVersion=1, source=source,
                computer='RealDesktop', catalogId='real-json', typeProfileId='real-types')


def test_all_real_products_and_limited_rules(client):
    data = json.loads((DATA / 'catalog.json').read_text())
    provenance = json.loads((DATA / 'sources.json').read_text())['models']
    assert Counter(m['category'] for m in data['models']) == dict.fromkeys(
        ['CPU', 'RAM', 'SSD', 'HDD', 'GPU', 'Fan', 'Motherboard', 'PSU', 'Chassis'], 2)
    assert set(provenance) == {m['id'] for m in data['models']}
    for model in data['models']:
        source = provenance[model['id']]
        assert source['url'].startswith('https://') and source['checked_on'] == '2026-11-20'
        assert set(source['fields']) == set(model['specifications']) and source['notes']
    # Type-check every record, including products absent from the demonstration.
    text = 'Desktop "RealDesktop" {\n' + '\n'.join(
        f'{m["category"]} C{i} {{ ModelRef: "{m["id"]}" }}'
        for i, m in enumerate(data['models'])) + '\n}'
    result = client.post('/api/v1/validate', json=request(text)).json()
    assert result['status'] == 'passed', result
    assert len(result['instances']) == 18
    demo = (DATA / 'desktop.dsl').read_text()
    result = client.post('/api/v1/validate', json=request(demo)).json()
    assert result['status'] == 'passed' and len(result['requirements']) == 3
    assert result['completion']['status'] == 'profile_missing'
    mismatch = demo.replace('MainCPU.Socket == Board.Socket', 'MainCPU.Socket == "AM4"')
    result = client.post('/api/v1/validate', json=request(mismatch)).json()
    assert result['status'] == 'failed' and result['requirements'][0]['status'] == 'failed'


@pytest.mark.skipif(NODE is None, reason='Node required for actual project codec')
def test_real_picker_and_editable_project(client):
    categories = client.get('/api/v1/catalogs/real-json/categories').json()
    assert len(categories['categories']) == 9
    assert all(c['modelCount'] == 2 for c in categories['categories'])
    page = client.get('/api/v1/catalogs/real-json/models', params={'category': 'CPU', 'q': '7600'}).json()
    assert page['total'] == 1
    detail = client.get('/api/v1/catalogs/real-json/model', params={
        'modelId': page['models'][0]['id'], 'snapshot': categories['snapshot']}).json()['model']
    script = """
const fs=require('node:fs'), assert=require('node:assert/strict');
const base=process.argv[1], project=require(base+'/project.js'), author=require(base+'/author.js');
const draft=project.decode(fs.readFileSync(process.argv[2],'utf8'));
assert.deepEqual(project.decode(project.encode(draft)),draft);
const picked=require(base+'/picker.js').component(JSON.parse(process.argv[3]),'MainCPU',[]);
assert.deepEqual(picked,draft.components[0]);
console.log(author.generate(draft));
"""
    output = subprocess.run([NODE, '-e', script, str(ROOT / 'ide/frontend'),
        str(DATA / 'real-desktop.hardware-project.json'), json.dumps(detail)],
        check=True, capture_output=True, text=True, encoding='utf-8', timeout=10).stdout
    result = client.post('/api/v1/validate', json=request(output)).json()
    assert result['status'] == 'passed' and len(result['instances']) == 9
    # Editable subset deliberately contains no rules; it must not claim three checks.
    assert result['requirements'] == []


def test_seed_inserts_then_verifies():
    text = (DATA / 'catalog.json').read_text()
    envelope = dict(_id=REVISION, storage_version=1, catalog_json=text)
    collection = Mock()
    collection.find_one.side_effect = [None, envelope]
    assert publish(collection, text).startswith('Imported')
    collection.insert_one.assert_called_once_with(envelope)


def test_seed_existing_revision_never_overwritten():
    text = (DATA / 'catalog.json').read_text()
    collection = Mock()
    collection.find_one.return_value = dict(_id=REVISION, storage_version=1, catalog_json=text)
    assert publish(collection, text).startswith('Already present')
    with pytest.raises(ValueError, match='refusing to overwrite'):
        publish(collection, text + '\n')
    collection.insert_one.assert_not_called()


def test_seed_command_preserves_exact_file_bytes(tmp_path, monkeypatch):
    import pymongo
    import hardware_dsl_ide.seed_real_catalog as seed
    path = tmp_path / 'catalog.json'
    text = '{\r\n  "example": 1\r\n}\r\n'
    path.write_bytes(text.encode('utf-8'))
    monkeypatch.setattr(seed, 'CATALOG', path)
    publish_spy = Mock(return_value='verified')
    monkeypatch.setattr(seed, 'publish', publish_spy)
    mongo = MagicMock()
    monkeypatch.setattr(pymongo, 'MongoClient', mongo)
    assert seed.main() == 0
    assert publish_spy.call_args.args[1] == text


# Keep historical examples independent of the current IDE defaults.
pytestmark = pytest.mark.usefixtures("legacy_resources")
