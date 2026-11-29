"""Catalog editing boundaries and publication in isolated temporary directories."""
import copy
import json
import subprocess
from pathlib import Path
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from hardware_dsl_ide.app import create_app
from hardware_dsl_ide.registry import ResourceRegistry
from hardware_dsl_ide import catalog_admin as admin
from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from test_authoring import NODE

ROOT=Path(__file__).resolve().parents[2]
TOKEN='catalog-admin-test-only-token-1234567890'


@pytest.fixture
def setup(tmp_path):
    catalog=tmp_path/'base.json'
    catalog.write_text('{"schema_version":1,"categories":[{"name":"CPU"}],"models":[{"id":"cpu","name":"CPU","category":"CPU","specifications":{"CoreCount":9007199254740993,"TDP":{"value":1.230000000000000000001,"unit":"W"}}}]}',encoding='utf-8')
    config=tmp_path/'backend.json'
    config.write_text(json.dumps(dict(schema_version=1,catalogs={
        'base':dict(backend='json',path='base.json',revision='base'),
        'real-mongo':dict(backend='mongo',uri_env='TEST_CATALOG_MONGO',database='test',collection='snapshots',revision='base')},
        type_profiles={'types':str(ROOT/'data/real_hardware/types.json')},completion_profiles={})))
    registry=ResourceRegistry(config)
    with TestClient(create_app(token=TOKEN,registry=registry),headers={'X-DSL-Token':TOKEN}) as client:
        yield client,registry,catalog,config


def loaded(client):
    value=client.get('/api/v1/catalog-editor/base').json()
    return dict(catalogId='base',snapshot=value['snapshot'],document=value['document'],typeProfileId='types')


def publish(client,payload,revision='test-v1'):
    review=client.post('/api/v1/catalog-editor/review',json=payload)
    assert review.status_code==200,review.text
    return client.post('/api/v1/catalog-editor/publish',json={**payload,'revision':revision,'reviewedHash':review.json()['reviewedHash']})


def test_exact_roundtrip_publish_restart_and_unchanged_base(setup):
    client,registry,base,config=setup;original=base.read_bytes();payload=loaded(client)
    value=payload['document']['models'][0]['specifications']['value']
    assert value[0]['node']['value']=='9007199254740993'
    assert value[1]['node']['value'][0]['node']['value']=='1.230000000000000000001'
    payload['document']['models'][0]['name']='Reviewed CPU'
    review=client.post('/api/v1/catalog-editor/review',json=payload).json()
    assert review['changes']['changed']==['cpu'] and review['typeChecked']
    imported=client.post('/api/v1/catalog-editor/import',json={'text':review['catalogText']}).json()
    assert imported['document']==payload['document']
    response=publish(client,payload);assert response.status_code==200,response.text
    assert base.read_bytes()==original
    again=ResourceRegistry(config)
    model=again.catalog_index('managed-json-test-v1')[0].get_model('cpu')
    assert model.name=='Reviewed CPU' and model.specifications['CoreCount']==9007199254740993
    assert str(model.specifications['TDP']['value'])=='1.230000000000000000001'
    assert again.load('managed-json-test-v1','types',None)[4]=='managed-test-v1'
    assert publish(client,payload).status_code==409
    assert not list(registry.managed_dir.glob('*.tmp'))


def test_stale_and_changed_reviews_do_not_write(setup):
    client,registry,base,_=setup;p=loaded(client)
    digest=client.post('/api/v1/catalog-editor/review',json=p).json()['reviewedHash']
    p['document']['models'][0]['name']='Changed after review'
    response=client.post('/api/v1/catalog-editor/publish',json={**p,'revision':'changed','reviewedHash':digest})
    assert response.status_code==409
    base.write_bytes(base.read_bytes()+b'\n')
    assert client.post('/api/v1/catalog-editor/review',json=p).status_code==409
    assert not registry.managed_dir.exists()


@pytest.mark.parametrize('bad',['duplicate_property','unknown_category','reserved_category','type','bad_number','number_exponent','shape','unicode','depth','count','node_count'])
def test_review_rejects_invalid_edits(setup,bad):
    client,_,_,_=setup;p=loaded(client);m=p['document']['models'][0];spec=m['specifications']
    if bad=='duplicate_property':spec['value'].append(copy.deepcopy(spec['value'][0]))
    if bad=='unknown_category':m['category']='Missing'
    if bad=='reserved_category':p['document']['categories'][0]['name']='Config'
    if bad=='type':spec['value'][0]['node']={'kind':'string','value':'many'}
    if bad=='bad_number':spec['value'][0]['node']['value']='NaN'
    if bad=='number_exponent':spec['value'][0]['node']['value']='1e9999999999999999999999999999'
    if bad=='shape':m['private']='unknown'
    if bad=='unicode':m['name']='\ud800'
    if bad=='depth':
        for _ in range(18):spec['value']=[{'key':'deep','node':copy.deepcopy(spec)}]
    if bad=='count':p['document']['models']*=201
    if bad=='node_count':spec['value'].append({'key':'big','node':{'kind':'array','value':[{'kind':'null','value':''}]*10001}})
    # Encode ASCII escapes so the Unicode case reaches the server validator.
    response=client.post('/api/v1/catalog-editor/review',content=json.dumps(p),headers={'Content-Type':'application/json'})
    assert response.status_code in (413,422),response.text


def test_request_and_auth_boundaries(setup):
    client,registry,_,_=setup;p=loaded(client)
    assert client.get('/api/v1/catalog-editor/base',headers={'X-DSL-Token':''}).status_code==401
    assert client.post('/api/v1/catalog-editor/review',json=p,headers={'Origin':'https://evil.example'}).status_code==403
    assert client.post('/api/v1/catalog-editor/review',json={**p,'path':'secret'}).status_code==422
    assert client.post('/api/v1/catalog-editor/publish',json={**p,'revision':'../escape','reviewedHash':'0'*64}).status_code==422
    assert publish(client,p,'CON').status_code==422
    assert not registry.managed_dir.exists()
    assert client.post('/api/v1/catalog-editor/import',json={'text':'{"schema_version":1,"schema_version":1}'}).status_code==422


def test_schema_only_added_removed_and_nested_values(setup):
    client,_,_,_=setup;p=loaded(client);p['typeProfileId']=None
    p['document']['categories'].append({'name':'FutureDevice','description':'New data-defined category'})
    p['document']['models']=[dict(id='new',name='New',category='FutureDevice',manufacturer=None,specifications={
        'kind':'object','value':[{'key':'nested','node':{'kind':'array','value':[
            {'kind':'boolean','value':'true'},{'kind':'null','value':''},{'kind':'string','value':'quote " and newline\n'}]}}]})]
    result=client.post('/api/v1/catalog-editor/review',json=p).json()
    assert result['changes']['added']==['new'] and result['changes']['removed']==['cpu'] and not result['typeChecked']
    model=JsonCatalogRepository(result['catalogText']).get_model('new')
    assert model.specifications['nested']==(True,None,'quote " and newline\n')


def test_mongo_mirror_idempotency_conflict_and_failure(setup,monkeypatch):
    import pymongo
    from pymongo.errors import DuplicateKeyError, ServerSelectionTimeoutError
    client,registry,_,_=setup;p=loaded(client);published=publish(client,p).json()
    class Collection:
        write_concern=MagicMock(acknowledged=True)
        document=None
        def insert_one(self,doc):
            if self.document is not None:raise DuplicateKeyError('exists')
            self.document=copy.deepcopy(doc)
        def find_one(self,query):return self.document
    collection=Collection();factory=MagicMock()
    factory.return_value.__enter__.return_value.__getitem__.return_value.__getitem__.return_value=collection
    monkeypatch.setattr(pymongo,'MongoClient',factory);monkeypatch.setenv('TEST_CATALOG_MONGO','mongodb://test.invalid')
    request=dict(revision='test-v1',snapshot=published['snapshot'])
    for _ in range(2):assert client.post('/api/v1/catalog-editor/mirror',json=request).status_code==200
    assert collection.document['_id']=='managed-test-v1'
    original=collection.document['catalog_json'];collection.document['catalog_json']+='\n'
    assert client.post('/api/v1/catalog-editor/mirror',json=request).status_code==409
    assert (registry.managed_dir/'test-v1.json').read_bytes()==original.encode()
    factory.side_effect=ServerSelectionTimeoutError('private URI must not appear')
    result=client.post('/api/v1/catalog-editor/mirror',json=request)
    assert result.status_code==503 and 'private URI' not in result.text


@pytest.mark.skipif(NODE is None,reason='Node required for UI callbacks')
def test_catalog_ui_callbacks():
    subprocess.run([NODE,str(Path(__file__).with_name('catalog_ui_smoke.cjs')),
                    str(ROOT/'ide/frontend/catalog-ui.js')],
                   check=True,capture_output=True,text=True,timeout=10)
