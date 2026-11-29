"""Local launcher boundaries and a catalog-to-computer release journey."""
import json
from pathlib import Path
import subprocess
from unittest.mock import MagicMock

import pytest
from test_authoring import NODE
from test_catalog_admin import setup, loaded, publish
import hardware_dsl_ide.__main__ as launcher

ROOT=Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def isolate_launcher_environment(monkeypatch):
    monkeypatch.delenv('HARDWARE_DSL_MONGO_URI', raising=False)
    monkeypatch.delenv('HARDWARE_DSL_IDE_CONFIG', raising=False)


def test_check_does_not_start_or_generate_token(monkeypatch,capsys):
    monkeypatch.setattr(launcher,'preflight',lambda:[])
    token=MagicMock();monkeypatch.setattr(launcher.secrets,'token_urlsafe',token)
    assert launcher.main(['--check'])==0
    token.assert_not_called()
    assert 'checks passed' in capsys.readouterr().out


@pytest.mark.parametrize('configured',[False,True])
def test_launcher_keeps_loopback_and_token_private_from_files(monkeypatch,capsys,configured):
    import uvicorn
    import hardware_dsl_ide.app as service
    monkeypatch.setattr(launcher,'preflight',lambda:[])
    token='test-only-launch-token-1234567890123456'
    if configured:monkeypatch.setenv('HARDWARE_DSL_IDE_TOKEN',token)
    else:monkeypatch.delenv('HARDWARE_DSL_IDE_TOKEN',raising=False)
    monkeypatch.setattr(launcher.secrets,'token_urlsafe',lambda n:token)
    create=MagicMock(return_value='test-app');run=MagicMock()
    monkeypatch.setattr(service,'create_app',create);monkeypatch.setattr(uvicorn,'run',run)
    assert launcher.main([])==0
    create.assert_called_once_with(token=token)
    run.assert_called_once_with('test-app',host='127.0.0.1',port=8765,workers=1,access_log=False,log_level='warning')
    output=capsys.readouterr().out
    assert ('Session token (copy' in output)==(not configured)
    if configured:assert token not in output


def test_preflight_errors_do_not_start(monkeypatch,capsys):
    socket=MagicMock();socket.return_value.__enter__.return_value.connect_ex.return_value=0
    monkeypatch.setattr(launcher.socket,'socket',socket)
    monkeypatch.setenv('HARDWARE_DSL_IDE_TOKEN','short')
    monkeypatch.setattr(launcher.importlib.util,'find_spec',lambda name:None)
    assert launcher.main(['--check'])==1
    output=capsys.readouterr().err
    assert 'already in use' in output and '32 ASCII' in output and 'Missing dependency' in output
    assert 'short' not in output


@pytest.mark.skipif(NODE is None,reason='Node required for actual picker/project modules')
def test_published_catalog_to_saved_project_and_bounded_validation(setup):
    client,registry,base,config=setup
    draft=loaded(client);draft['document']['models'][0]['name']='Local release journey CPU'
    result=publish(client,draft,'journey');assert result.status_code==200
    catalog_id=result.json()['catalogId']
    search=client.get(f'/api/v1/catalogs/{catalog_id}/models',params={'q':'release journey'}).json()
    assert search['total']==1
    model=client.get(f'/api/v1/catalogs/{catalog_id}/model',params={'modelId':'cpu','snapshot':search['snapshot']}).json()['model']
    script="""
const assert=require('node:assert/strict'),base=process.argv[1];
const picker=require(base+'/picker.js'),project=require(base+'/project.js'),author=require(base+'/author.js');
const draft={modelType:'Desktop',name:'ReleaseJourney',components:[picker.component(JSON.parse(process.argv[2]),'MainCPU',[])]};
const saved=project.encode(draft),reopened=project.decode(saved);
assert.equal(project.encode(reopened),saved);
console.log(author.generate(reopened));
"""
    source=subprocess.run([NODE,'-e',script,str(ROOT/'ide/frontend'),json.dumps(model)],
        check=True,capture_output=True,text=True,encoding='utf-8',timeout=10).stdout
    request=dict(documentId='journey.dsl',documentVersion=1,source=source)
    # No monkeypatch: exercise the actual bounded parser entry point.
    parsed=client.post('/api/v1/parse',json=request)
    assert parsed.status_code==200 and parsed.json()['status']=='parsed',parsed.text
    response=client.post('/api/v1/validate',json={**request,'computer':'ReleaseJourney',
        'catalogId':catalog_id,'typeProfileId':'types'})
    data=response.json();assert data['status']=='passed',data
    assert data['instances'][0]['catalogModelId']=='cpu'
    assert data['completion']['status']=='profile_missing'
