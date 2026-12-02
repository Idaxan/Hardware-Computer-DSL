"""Catalog API -> actual picker conversion -> project save/open -> DSL parse."""
import json
import subprocess
from pathlib import Path
import pytest
from hardware_dsl.parser import parse_program
from test_authoring import NODE

pytest.importorskip('fastapi')
from fastapi.testclient import TestClient
from hardware_dsl_ide.app import create_app


@pytest.mark.skipif(NODE is None, reason='Node required for drag handler checks')
def test_catalog_drag_handlers():
    subprocess.run([NODE, str(Path(__file__).with_name('drag_ui_smoke.cjs')),
                    str(Path(__file__).resolve().parents[2]/'ide/frontend')],
                   check=True, timeout=10)


@pytest.mark.skipif(NODE is None, reason='Node required for picker integration')
def test_catalog_picker_project_roundtrip():
    token = 'picker-test-token-only-123456789012345'
    with TestClient(create_app(token=token),headers={'X-DSL-Token':token}) as client:
        categories=client.get('/api/v1/catalogs/starter-json/categories').json()
        page=client.get('/api/v1/catalogs/starter-json/models',params={'category':'CPU','q':'a6','snapshot':categories['snapshot']}).json()
        assert len(page['models'])==1
        detail=client.get('/api/v1/catalogs/starter-json/model',params={'modelId':page['models'][0]['id'],'snapshot':page['snapshot']}).json()
    folder=Path(__file__).resolve().parents[2]/'ide/frontend'
    script="""
const assert=require('node:assert/strict');
const picker=require(process.argv[1]+'/picker.js');
const project=require(process.argv[1]+'/project.js');
const author=require(process.argv[1]+'/author.js');
const model=JSON.parse(process.argv[2]);
const component=picker.component(model,'MainCPU',[]);
assert.throws(()=>picker.component(model,'MainCPU',['MainCPU']));
assert.throws(()=>picker.component(model,'Config',[]));
assert.throws(()=>picker.component(model,'Bad }',[]));
const draft={modelType:'Desktop',name:'Picked',components:[component]};
console.log(author.generate(project.decode(project.encode(draft))));
"""
    result=subprocess.run([NODE,'-e',script,str(folder),json.dumps(detail['model'])],text=True,encoding='utf-8',capture_output=True,check=True,timeout=10)
    component=parse_program(result.stdout,source_id='picked.dsl').declarations[0].items[0]
    assert component.category.text=='CPU' and component.name.text=='MainCPU'
    assert component.properties[0].value.value=='sample-cpu-a6'


# Keep historical examples independent of the current IDE defaults.
pytestmark = pytest.mark.usefixtures("legacy_resources")
