"""Real desktop profile acceptance; mutations are confined to temporary catalogs."""
import json
import re
from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from hardware_dsl.parser import parse_program
from hardware_dsl_ide.app import create_app
from hardware_dsl_ide.models import ValidateRequest
from hardware_dsl_ide.registry import ResourceRegistry, default_registry
from hardware_dsl_ide.validation import validate
from hardware_dsl_ide.catalog_admin import load,review,ReviewRequest

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/'data/complete_desktop_v1'
SOURCE=(ROOT/'ide/examples/complete-desktop.dsl').read_text()


def payload(source=SOURCE,option='Standard16'):
    return ValidateRequest(documentId='complete.dsl',documentVersion=1,source=source,
        computer='CompleteDesktop',catalogId='complete-desktop-json',typeProfileId='complete-desktop-types',
        completionProfileId='real-desktop-v1',mode='complete',selections={'MemoryChoice':[option]})


def check(source=SOURCE,registry=None,option='Standard16'):
    return validate(parse_program(source,source_id='complete.dsl'),payload(source,option),registry or default_registry())


def mutated_registry(tmp_path,category,field,value,remove=False):
    data=json.loads((DATA/'catalog.json').read_text())
    for model in data['models']:
        if model['category']==category:
            if remove: model['specifications'].pop(field)
            else: model['specifications'][field]=value
    (tmp_path/'catalog.json').write_text(json.dumps(data))
    config=json.loads((ROOT/'data/ide/backend.json').read_text())
    config['catalogs']={'complete-desktop-json':dict(backend='json',path='catalog.json',revision='test')}
    config['type_profiles']={'complete-desktop-types':str(DATA/'types.json')}
    config['completion_profiles']={'real-desktop-v1':dict(path=str(DATA/'completion.json'),name='real-desktop-v1')}
    (tmp_path/'backend.json').write_text(json.dumps(config))
    return ResourceRegistry(tmp_path/'backend.json')


def test_all_products_and_three_complete_choices():
    registry=default_registry();draft=load(registry,'complete-desktop-json')
    reviewed=review(registry,ReviewRequest(catalogId=draft['catalogId'],snapshot=draft['snapshot'],document=draft['document'],typeProfileId='complete-desktop-types'))
    assert reviewed['modelCount']==40 and reviewed['typeChecked']
    for option in ['Basic8','Standard16','Expanded32']:
        report=check(option=option)
        assert report['status']=='passed',report
        assert report['completion'].status=='satisfied'
        assert len(report['instances'])==8 and len(report['requirements'])==15


@pytest.mark.parametrize('category',['CPU','Motherboard','RAM','SSD','GPU','PSU','Chassis','CPUCooler'])
def test_missing_essential_hardware_fails_completion(category):
    # Test the profile itself, independently of rule references to absent components.
    catalog=json.loads((DATA/'catalog.json').read_text())
    by_category={m['category']:m for m in catalog['models']}
    source='Desktop "CompleteDesktop" { '+ ' '.join(
        f'{c} C{i} {{ ModelRef: "{m["id"]}" }}' for i,(c,m) in enumerate(by_category.items()) if c!=category)+' }'
    p=payload(source).model_copy(update={'selections':{}})
    report=validate(parse_program(source,source_id='missing.dsl'),p,default_registry())
    assert report['status']=='failed' and not report['constraintsEvaluated']
    assert any(d.code=='CONFIG_COMPLETION_INCOMPLETE' and category in d.message for d in report['diagnostics'])


@pytest.mark.parametrize('category,field',[
    ('CPU','Socket'),('CPUCooler','SupportedSockets'),('CPUCooler','Height'),
    ('GPU','RecommendedPSU'),('PSU','PCIe8PinCableCount'),('Motherboard','PrimaryM2FormFactors'),
])
def test_unknown_required_facts_fail_typing(tmp_path,category,field):
    report=check(registry=mutated_registry(tmp_path,category,field,None,remove=True))
    assert report['status']=='failed' and report['stage']=='typing'
    assert any(d.code=='TYPE_MISSING_PROPERTY' for d in report['diagnostics'])


@pytest.mark.parametrize('category,field,value,message',[
    ('CPU','Socket','AM4','CPU socket mismatch'),
    ('CPUCooler','SupportedSockets',['LGA1700'],'Cooler mounting socket mismatch'),
    ('CPUCooler','Height',{'value':180,'unit':'mm'},'CPU cooler exceeds case height'),
    ('GPU','Length_mm',{'value':500,'unit':'mm'},'GPU exceeds case length'),
    ('PSU','Wattage',{'value':400,'unit':'W'},'PSU below GPU manufacturer recommendation'),
    ('PSU','PCIe8PinCableCount',0,'Insufficient PCIe 8-pin power cables'),
    ('PSU','Length_mm',{'value':200,'unit':'mm'},'PSU exceeds case length'),
    ('RAM','FormFactor','SODIMM','Memory form factor mismatch'),
    ('Motherboard','PrimaryM2Slots',0,'This example needs the primary M.2 slot'),
    ('SSD','Interface','SATA','SSD interface mismatch'),
])
def test_incompatible_known_facts_fail_rules(tmp_path,category,field,value,message):
    report=check(registry=mutated_registry(tmp_path,category,field,value))
    assert report['status']=='failed' and report['stage']=='constraints',report
    assert any(r['status']=='failed' and r['message']==message for r in report['requirements'])


def test_complete_publication_and_selected_options(tmp_path):
    token='complete-profile-test-only-token-123456789'
    with TestClient(create_app(token=token,published_dir=tmp_path/'published'),headers={'X-DSL-Token':token}) as client:
        request=payload().model_dump(by_alias=True)
        response=client.post('/api/v1/computer-models/publish',json={**request,'modelId':'complete-test','modelVersion':1})
        assert response.status_code==200,response.text
        assert response.json()['publicationCheck']['completion']['status']=='satisfied'
        for option in ['Basic8','Standard16','Expanded32']:
            response=client.post('/api/v1/computer-models/complete-test/versions/1/validate',json={'selections':{'MemoryChoice':[option]}})
            assert response.status_code==200,response.text
            report=response.json()
            assert report['status']=='passed' and report['completion']['status']=='satisfied'
            assert report['commerce']['readyForCheckout'] is False
        absent=re.sub(r'    CPUCooler Cooler \{[^}]+\}\n','',SOURCE)
        response=client.post('/api/v1/computer-models/publish',json={**request,'source':absent,'modelId':'missing-cooler','modelVersion':1})
        assert response.status_code==422,response.text
        assert not (tmp_path/'published/missing-cooler/v1').exists()
