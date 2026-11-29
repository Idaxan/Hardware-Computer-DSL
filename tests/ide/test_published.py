"""Real bounded parser + immutable publication API, using temporary repositories."""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from hardware_dsl_ide.app import create_app
from hardware_dsl_ide.registry import ResourceRegistry

ROOT = Path(__file__).resolve().parents[2]
TOKEN = 'publication-test-token-1234567890123456'
BASE = '/api/v1/computer-models'


@pytest.fixture
def setup(tmp_path):
    for name, source in [('catalog.json', 'data/starter/catalog.json'),
                         ('types.json', 'data/starter/types.json'),
                         ('completion.json', 'tests/fixtures/configuration/illustrative_completion_profiles.json')]:
        (tmp_path/name).write_bytes((ROOT/source).read_bytes())
    config = dict(schema_version=1, catalogs={'sample':dict(backend='json',path='catalog.json',revision='sample-v1')},
                  type_profiles={'types':'types.json'}, completion_profiles={'complete':dict(path='completion.json',name='illustrative-desktop')})
    (tmp_path/'backend.json').write_text(json.dumps(config))
    registry = ResourceRegistry(tmp_path/'backend.json')
    request = dict(documentId='demo.dsl',documentVersion=1,source=(ROOT/'data/examples/published-desktop.dsl').read_text(),
                   computer='Starter',catalogId='sample',typeProfileId='types',completionProfileId='complete',
                   mode='complete',selections={'Processor':['Standard']},modelId='gaming-desktop',modelVersion=1)
    def app():
        return create_app(token=TOKEN,registry=registry,published_dir=tmp_path/'published')
    with TestClient(app(),headers={'X-DSL-Token':TOKEN}) as client:
        yield client, request, tmp_path, app


def test_publish_restart_pinned_resources_and_real_validation(setup):
    client, request, folder, app = setup
    response = client.post(BASE+'/publish',json=request)
    assert response.status_code == 200, response.text
    data = response.json()
    assert data['publicationCheck']['status'] == 'passed'
    assert data['publicationCheck']['completion']['status'] == 'satisfied'
    assert data['configurationGroups'][0]['id'] == 'Processor'
    assert data['products']['sample-cpu-a6']['category'] == 'CPU'
    assert (folder/'published/gaming-desktop/v1/model.dsl').exists()
    # Upstream edits cannot affect a published version after process restart.
    (folder/'catalog.json').write_text('{}')
    (folder/'types.json').write_text('{}')
    with TestClient(app(),headers={'X-DSL-Token':TOKEN}) as restarted:
        assert restarted.get(BASE+'/gaming-desktop/versions').json()['versions'] == [1]
        assert restarted.get(BASE+'/gaming-desktop/versions/1').json() == data
        valid = restarted.post(BASE+'/gaming-desktop/versions/1/validate',json={'selections':{'Processor':['Standard']}})
        assert valid.status_code == 200, valid.text
        assert valid.json()['status'] == 'passed'
        assert valid.json()['commerce']['readyForCheckout'] is False
        invalid = restarted.post(BASE+'/gaming-desktop/versions/1/validate',json={'selections':{'Processor':['IncompatibleDemo']}})
        assert invalid.json()['status'] == 'failed'
        assert any(r['status'] == 'failed' for r in invalid.json()['requirements'])
        missing = restarted.post(BASE+'/gaming-desktop/versions/1/validate',json={'selections':{}})
        assert missing.json()['stage'] == 'configuration'


def test_duplicate_version_and_corruption(setup):
    client, request, folder, _ = setup
    assert client.post(BASE+'/publish',json=request).status_code == 200
    duplicate = client.post(BASE+'/publish',json=request)
    assert duplicate.status_code == 409
    assert duplicate.json()['diagnostics'][0]['code'] == 'MODEL_VERSION_EXISTS'
    assert client.post(BASE+'/publish',json={**request,'modelVersion':2}).status_code == 200
    assert client.get(BASE+'/gaming-desktop/versions').json()['versions'] == [1,2]
    (folder/'published/gaming-desktop/v1/catalog.json').write_text('{}')
    assert client.get(BASE+'/gaming-desktop/versions/1').status_code == 409
    assert client.post(BASE+'/gaming-desktop/versions/1/validate',json={}).status_code == 409
    assert client.get(BASE+'/gaming-desktop/versions/2').status_code == 200


def test_rejected_publications_never_exposed(setup):
    client, request, folder, _ = setup
    bad = client.post(BASE+'/publish',json={**request,'selections':{'Processor':['IncompatibleDemo']}})
    assert bad.status_code == 422 and bad.json()['diagnostics'][0]['code'] == 'MODEL_PUBLICATION_REJECTED'
    assert client.post(BASE+'/publish',json={**request,'source':'invalid !!!'}).status_code == 422
    assert client.get(BASE+'/gaming-desktop/versions').json()['versions'] == []
    assert not list((folder/'published').glob('*/.publication-*'))


def test_request_and_auth_boundaries(setup):
    client, request, _, _ = setup
    for changes in ({'modelId':'../escape'}, {'modelVersion':True}, {'path':'secret'}, {'modelVersion':0}):
        assert client.post(BASE+'/publish',json={**request,**changes}).status_code == 422
    assert client.post(BASE+'/publish',json=request,headers={'X-DSL-Token':'wrong'}).status_code == 401
    assert client.get(BASE+'/gaming-desktop/versions/99').status_code == 404
    assert client.post(BASE+'/gaming-desktop/versions/1/validate',json={'source':'override'}).status_code == 422
