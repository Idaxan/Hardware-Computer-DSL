import json
from pathlib import Path
import pytest

pytest.importorskip('fastapi')
pytest.importorskip('httpx')
from fastapi.testclient import TestClient
from hardware_dsl_ide.app import create_app
from hardware_dsl_ide.registry import ResourceRegistry

ROOT=Path(__file__).resolve().parents[2]
TOKEN='test-only-browsing-token-1234567890123'


@pytest.fixture
def client():
    with TestClient(create_app(token=TOKEN), headers={'X-DSL-Token':TOKEN}) as client:
        yield client


def test_categories_and_pagination(client):
    response=client.get('/api/v1/catalogs/starter-json/categories')
    data=response.json()
    assert response.status_code==200 and len(data['categories'])==9
    assert all(c['modelCount']==3 for c in data['categories'])
    first=client.get('/api/v1/catalogs/starter-json/models?limit=10').json()
    assert first['total']==27 and first['nextOffset']==10
    second=client.get('/api/v1/catalogs/starter-json/models',params={'offset':10,'limit':100,'snapshot':first['snapshot']}).json()
    ids=[m['id'] for m in first['models']+second['models']]
    assert len(set(ids))==27 and ids==sorted(ids) and second['nextOffset'] is None
    assert client.get('/api/v1/catalogs/starter-json/models?offset=99').json()['models']==[]


def test_filter_search_and_detail(client):
    models=client.get('/api/v1/catalogs/starter-json/models',params={'category':'CPU','q':'A6'}).json()
    assert models['total']==1
    detail=client.get('/api/v1/catalogs/starter-json/model',params={'modelId':models['models'][0]['id']}).json()['model']
    assert detail['specifications']['TDP']=={'value':65,'unit':'W'}
    assert detail['id']=='sample-cpu-a6'
    assert client.get('/api/v1/catalogs/starter-json/models?q=%5E.*').json()['total']==0
    assert client.get('/api/v1/catalogs/starter-json/models?q=fictional').json()['total']==27


def test_profile_metadata(client):
    result=client.get('/api/v1/type-profiles/starter-types?category=CPU').json()
    assert set(result['categories'])=={'CPU'}
    assert result['categories']['CPU']['TDP']['type']['dimension']=='power'
    assert result['canonical']['power']=='W'
    assert next(u for u in result['units'] if u['symbol']=='W')['factor']=={'decimal':'1'}


@pytest.mark.parametrize('path', [
    '/catalogs/missing/categories', '/catalogs/starter-json/models?category=cpu',
    '/catalogs/starter-json/model?modelId=missing', '/type-profiles/missing',
    '/type-profiles/starter-types?category=Missing',
])
def test_unknown(client,path):
    assert client.get('/api/v1'+path).status_code==404


@pytest.mark.parametrize('query', ['limit=0','limit=101','offset=-1','offset=abc','snapshot=bad','q='+'x'*257])
def test_bad_query(client,query):
    assert client.get('/api/v1/catalogs/starter-json/models?'+query).status_code==422


def test_read_only_auth_and_mongo_unavailable(client,monkeypatch):
    assert client.get('/api/v1/catalogs/starter-json/models',headers={'X-DSL-Token':''}).status_code==401
    assert client.post('/api/v1/catalogs/starter-json/models',json={}).status_code==405
    monkeypatch.delenv('HARDWARE_DSL_MONGO_URI',raising=False)
    response=client.get('/api/v1/catalogs/starter-mongo/models')
    assert response.status_code==503
    assert response.json()['diagnostics']==[{'code':'IDE_MONGO_NOT_CONFIGURED'}]


def test_dynamic_category_exact_numbers_and_changed_snapshot(tmp_path):
    catalog=tmp_path/'catalog.json'
    catalog.write_text('{"schema_version":1,"categories":[{"name":"NewCategory"}],"models":[{"id":"new/part","name":"New part","category":"NewCategory","specifications":{"Decimal":1.234567890123456789,"Integer":12345678901234567890}}]}')
    config=tmp_path/'backend.json'
    config.write_text(json.dumps({'schema_version':1,'catalogs':{'custom':{'backend':'json','path':'catalog.json','revision':'v1'}},'type_profiles':{},'completion_profiles':{}}))
    with TestClient(create_app(token=TOKEN,registry=ResourceRegistry(config)),headers={'X-DSL-Token':TOKEN}) as client:
        listing=client.get('/api/v1/catalogs/custom/models').json()
        detail=client.get('/api/v1/catalogs/custom/model',params={'modelId':'new/part'}).json()['model']
        assert detail['specifications']['Decimal']=={'decimal':'1.234567890123456789'}
        assert detail['specifications']['Integer']=={'integer':'12345678901234567890'}
        catalog.write_text(catalog.read_text()+'\n')
        response=client.get('/api/v1/catalogs/custom/models',params={'snapshot':listing['snapshot']})
        assert response.status_code==409
        catalog.write_text('{}')
        assert client.get('/api/v1/catalogs/custom/categories').status_code==503


# Keep historical examples independent of the current IDE defaults.
pytestmark = pytest.mark.usefixtures("legacy_resources")
