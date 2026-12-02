"""Guided forms emit approved syntax; only Python evaluates hardware rules."""
import copy
import json
import subprocess
from pathlib import Path

import pytest
from test_authoring import NODE
from test_projects import roundtrip
from hardware_dsl.parser import parse_program

pytestmark = pytest.mark.skipif(NODE is None, reason='Node required for rules authoring')
ROOT = Path(__file__).resolve().parents[2]


def project():
    return json.loads((ROOT/'ide/examples/rules.hardware-project.json').read_text())


def test_version_three_roundtrip_and_multiple_blocks():
    p=project(); first=roundtrip(json.dumps(p))
    assert json.loads(first['saved'])==p
    assert roundtrip(first['saved'])==first
    ast=parse_program(first['source'],source_id='rules.dsl')
    assert type(ast.declarations[0]).__name__=='Ruleset'
    assert sum(type(x).__name__=='ConstraintsBlock' for x in ast.declarations[1].items)==2
    p['draft']['rules']['rulesets'][0]['requirements'][0]['message']='quote " }\nRuleset Fake { 😀'
    result=roundtrip(json.dumps(p))
    parsed=parse_program(result['source'],source_id='escaped.dsl')
    assert len(parsed.declarations)==2


@pytest.mark.parametrize('bad',['raw_reference','single_reference','operator','unit','number','boolean','null','unknown','empty_set','duplicate_set','surrogate','cr'])
def test_reject_invalid_rule_project(bad):
    p=project(); rules=p['draft']['rules']; r=rules['rulesets'][0]['requirements'][0]
    if bad=='raw_reference': r['left']['value']='A.B == true else "injected"'
    if bad=='single_reference': r['left']['value']='MainCPU'
    if bad=='operator': r['operator']='== 1 =='
    if bad=='unit': r['left']['unit']='W'
    if bad=='number': r['left']={'type':'number','value':'1e3','unit':''}
    if bad=='boolean': r['left']={'type':'boolean','value':'yes','unit':''}
    if bad=='null': r['left']={'type':'null','value':'ignored text','unit':''}
    if bad=='unknown': r['expression']='raw DSL'
    if bad=='empty_set': rules['rulesets'][0]['requirements']=[]
    if bad=='duplicate_set': rules['rulesets'].append(copy.deepcopy(rules['rulesets'][0]))
    if bad=='surrogate': r['message']='\ud800'
    if bad=='cr': r['message']='a\rb'
    assert 'error' in roundtrip(json.dumps(p))


def test_rules_pass_fail_error_and_repeated_apply(monkeypatch):
    from fastapi.testclient import TestClient
    import hardware_dsl_ide.app as service
    monkeypatch.setattr(service,'parse_program_bounded',parse_program)
    token='rule-authoring-test-token-only-1234567890'
    with TestClient(service.create_app(token=token),headers={'X-DSL-Token':token}) as client:
        def validate(p,option='Basic'):
            result=roundtrip(json.dumps(p));assert 'error' not in result,result
            return client.post('/api/v1/validate',json=dict(documentId='rules.dsl',documentVersion=1,
                source=result['source'],computer=p['draft']['name'],catalogId='real-json',typeProfileId='real-types',
                selections={'MemoryChoice':[option]})).json()
        p=project()
        for option in ['Basic','Upgrade']:
            result=validate(p,option)
            assert result['status']=='passed',result
            assert len(result['requirements'])==3
            assert result['completion']['status']=='profile_missing'
        p['draft']['rules']['blocks'][1].append({'kind':'apply','ruleset':'SocketMatch'})
        assert len(validate(p)['requirements'])==4
        p['draft']['rules']['blocks'][1][0]['right']['value']='16'
        result=validate(p)
        assert result['status']=='failed'
        assert [r['status'] for r in result['requirements']]==['passed','failed','passed','passed']
        assert validate(p,'Upgrade')['status']=='passed'
        p['draft']['rules']['blocks'][1][0]['right']['unit']='W'
        result=validate(p)
        assert result['status']=='failed' and result['diagnostics']
        p=project();p['draft']['rules']['blocks'][0][0]['ruleset']='Missing'
        assert validate(p)['status']=='failed'
        p=project();p['draft']['rules']['blocks'][1][0]['left']['value']='Missing.Capacity'
        assert validate(p)['status']=='failed'


@pytest.mark.parametrize('operator', ['==','!=','<','<=','>','>=','contains','in'])
def test_all_guided_operators_parse(operator):
    p=project();p['draft']['rules']['rulesets'][0]['requirements'][0]['operator']=operator
    source=roundtrip(json.dumps(p))['source']
    parse_program(source,source_id='operators.dsl')


def test_no_rules_saves_earliest_compatible_format():
    p=project();p['draft']['rules']={'rulesets':[],'blocks':[]}
    assert json.loads(roundtrip(json.dumps(p))['saved'])['version']==2
    p['draft']['groups']=[]
    assert json.loads(roundtrip(json.dumps(p))['saved'])['version']==1
    # An explicit empty Constraints block is syntax, not discarded data.
    p['draft']['rules']['blocks']=[[]]
    assert json.loads(roundtrip(json.dumps(p))['saved'])['version']==3


def test_rule_ui_callbacks_and_edit_guards():
    subprocess.run([NODE,str(Path(__file__).with_name('rules_ui_smoke.cjs')),
        str(ROOT/'ide/frontend/rules-ui.js'),str(ROOT/'ide/frontend/rules.js')],
        check=True,capture_output=True,text=True,timeout=10)


# Keep historical examples independent of the current IDE defaults.
pytestmark = [pytestmark, pytest.mark.usefixtures("legacy_resources")]
