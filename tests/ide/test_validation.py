from pathlib import Path
import json
from concurrent.futures import ThreadPoolExecutor
from threading import Event
import pytest

pytest.importorskip('fastapi')
pytest.importorskip('httpx')
from fastapi.testclient import TestClient
import hardware_dsl_ide.app as service
from hardware_dsl_ide.registry import ResourceRegistry
from hardware_dsl.parser import parse_program

ROOT = Path(__file__).resolve().parents[2]
TOKEN = 'test-only-validation-token-1234567890'
REQUEST = dict(documentId='starter.dsl', documentVersion=2,
               source=(ROOT/'data/starter/desktop.dsl').read_text(encoding='utf-8'),
               computer='Starter', catalogId='starter-json', typeProfileId='starter-types')


@pytest.fixture
def client(monkeypatch):
    # Existing Step 1 tests exercise real bounded parsing; semantic cases use the
    # same grammar in-process to avoid repeated worker startup.
    monkeypatch.setattr(service, 'parse_program_bounded', parse_program)
    with TestClient(service.create_app(token=TOKEN), headers={'X-DSL-Token':TOKEN}) as client:
        yield client


def test_draft_and_capabilities(client):
    options=client.get('/api/v1/capabilities').json()['validationOptions']
    assert {c['id'] for c in options['catalogs']} >= {'starter-json','starter-mongo','real-json','real-mongo'}
    assert 'uri_env' not in json.dumps(options) and 'path' not in json.dumps(options)
    response=client.post('/api/v1/validate',json=REQUEST)
    data=response.json()
    assert response.status_code==200 and data['status']=='passed'
    assert data['documentVersion']==2 and data['catalogRevision']=='starter-samples-v1'
    assert data['mode']=='draft' and data['completion']['status']=='profile_missing'
    assert len(data['instances'])==9 and len(data['requirements'])==8
    assert data['constraintsEvaluated']


@pytest.mark.parametrize('profile,status', [('illustrative-desktop','passed'),(None,'failed'),('illustrative-laptop','failed')])
def test_complete_profiles(client,profile,status):
    result=client.post('/api/v1/validate',json={**REQUEST,'mode':'complete','completionProfileId':profile}).json()
    assert result['status']==status
    if status=='passed': assert result['completion']['status']=='satisfied'
    else: assert result['stage']=='configuration' and not result['constraintsEvaluated']


@pytest.mark.parametrize('field', ['catalogId','typeProfileId','completionProfileId'])
def test_unknown_ids(client,field):
    response=client.post('/api/v1/validate',json={**REQUEST,field:'../../not-allowed'})
    assert response.status_code==404
    assert response.json()['diagnostics'][0]['code']=='IDE_UNKNOWN_RESOURCE'


@pytest.mark.parametrize('changes', [{'mode':'automatic'}, {'selections':{'G':'Option'}}, {'selections':{'G':[1]}}, {'mongoUri':'mongodb://private'}, {'path':'C:/secret'}, {'computer':1}])
def test_strict_request(client,changes):
    assert client.post('/api/v1/validate',json={**REQUEST,**changes}).status_code==422


@pytest.mark.parametrize('source,stage', [
    ('Desktop','parse'),
    ('Desktop "Starter" { CPU C {ModelRef: "missing"} }','resolution'),
    ('Desktop "Starter" { CPU C {CoreCount: "six"} }','typing'),
    ('Desktop "Other" {}','configuration'),
])
def test_pipeline_failures(client,source,stage):
    response=client.post('/api/v1/validate',json={**REQUEST,'source':source})
    data=response.json()
    assert response.status_code==200 and data['status'] in ('failed','invalid')
    assert data['stage']==stage and data['diagnostics']


def test_repeated_rules_and_false_vs_runtime(client):
    source='''Ruleset R { require false else "failed as intended" }
Desktop "Starter" {
 Constraints { apply R require 1 / 0 > 1 else "not a false result" }
 Constraints { apply R require true else "passes" }
}'''
    data=client.post('/api/v1/validate',json={**REQUEST,'source':source}).json()
    assert data['status']=='failed'
    assert [r['status'] for r in data['requirements']]==['failed','error','failed','passed']
    assert data['requirements'][0]['message']=='failed as intended'
    assert data['requirements'][1]['message'] is None
    assert data['diagnostics'][0]['code']=='EVAL_DIVISION_BY_ZERO'
    assert data['requirements'][2]['applicationSpan']['source_id']=='starter.dsl'


def test_bundle_selections(client):
    source='''Desktop "Starter" { Config Kit { minSelections: 1 maxSelections: 1
 Pair {Components: [{ModelRef: "sample-ram-ddr5-32", Quantity: 2, InstancePrefix: "Memory"}]} } }'''
    good=client.post('/api/v1/validate',json={**REQUEST,'source':source,'selections':{'Kit':['Pair']}}).json()
    assert good['status']=='passed' and len(good['instances'])==2
    bad=client.post('/api/v1/validate',json={**REQUEST,'source':source,'selections':{}}).json()
    assert bad['status']=='failed' and bad['stage']=='configuration'


def test_failed_requirement_identifies_hardware_and_sources(client):
    source = REQUEST['source'].replace('sample-cpu-a6', 'sample-cpu-b8')
    data = client.post('/api/v1/validate', json={**REQUEST, 'source': source}).json()
    rule = next(r for r in data['requirements'] if r['message'] == 'CPU socket mismatch')
    assert rule['status'] == 'failed'
    assert {h['name'] for h in rule['hardware']} == {'MainCPU', 'Board'}
    assert {h['catalogModelId'] for h in rule['hardware']} == {'sample-cpu-b8', 'sample-motherboard-a-ddr5'}
    for hardware in rule['hardware']:
        span = hardware['span']
        assert hardware['name'] in source[span['start']['offset']:span['end']['offset']]


def test_applied_rule_resolves_selected_bundle_alias_without_guessing(client):
    source = '''Ruleset R { require RAM.Capacity < 1 GB else "Memory limit" }
Desktop "Starter" { Config Kit { minSelections: 1 maxSelections: 1
 Pair {Components: [{ModelRef: "sample-ram-ddr5-32", InstancePrefix: "Memory"}]} }
 Constraints { apply R require false else "Global issue" } }'''
    data = client.post('/api/v1/validate', json={**REQUEST, 'source': source, 'selections': {'Kit': ['Pair']}}).json()
    assert data['status'] == 'failed' and data['stage'] == 'constraints'
    rule = data['requirements'][0]
    assert rule['ruleset'] == 'R' and len(rule['hardware']) == 1
    assert rule['hardware'][0]['catalogModelId'] == 'sample-ram-ddr5-32'
    assert rule['hardware'][0]['name'] == data['instances'][0]['name']
    assert data['requirements'][1]['hardware'] == []


def test_missing_mongo_env_is_sanitized(client,monkeypatch):
    monkeypatch.delenv('HARDWARE_DSL_MONGO_URI',raising=False)
    response=client.post('/api/v1/validate',json={**REQUEST,'catalogId':'starter-mongo'})
    assert response.status_code==503
    assert response.json()['diagnostics']==[{'code':'IDE_MONGO_NOT_CONFIGURED'}]


def test_config_paths_resolve_relative_to_config(tmp_path,monkeypatch):
    config=json.loads((ROOT/'data/ide/archive/backend.json').read_text())
    config['catalogs']['starter-json']['path']=str(ROOT/'data/starter/catalog.json')
    config['type_profiles']['starter-types']=str(ROOT/'data/starter/types.json')
    config['completion_profiles']={}
    path=tmp_path/'backend.json'; path.write_text(json.dumps(config))
    monkeypatch.chdir(tmp_path)
    repo,*_=ResourceRegistry(path).load('starter-json','starter-types',None)
    assert repo.get_model('sample-cpu-a6') is not None
    path.write_text('{"schema_version":1,"schema_version":1}')
    with pytest.raises(ValueError): ResourceRegistry(path)


def test_validation_and_parse_share_gate(client,monkeypatch):
    entered,release=Event(),Event()
    def slow(text,*,source_id):
        entered.set(); assert release.wait(10)
        return parse_program(text,source_id=source_id)
    monkeypatch.setattr(service,'parse_program_bounded',slow)
    with ThreadPoolExecutor() as pool:
        future=pool.submit(client.post,'/api/v1/validate',json=REQUEST)
        try:
            assert entered.wait(5)
            other={k:REQUEST[k] for k in ('documentId','documentVersion','source')}
            assert client.post('/api/v1/parse',json=other).status_code==429
        finally: release.set()
        assert future.result(timeout=5).json()['status']=='passed'


# Keep historical examples independent of the current IDE defaults.
pytestmark = pytest.mark.usefixtures("legacy_resources")
