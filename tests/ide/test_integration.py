"""Step 6: browser-generated text through the API, plus client boundary contracts."""
import json
import subprocess
from pathlib import Path

import pytest
pytest.importorskip('fastapi')
pytest.importorskip('httpx')
from fastapi.testclient import TestClient
import hardware_dsl_ide.app as service
from hardware_dsl.parser import parse_program
from test_authoring import emit, draft, NODE

pytestmark = pytest.mark.skipif(NODE is None, reason='Node required for browser boundary integration')
WORKSPACE = Path(__file__).resolve().parents[2] / 'ide/frontend/workspace.js'
TOKEN = 'test-integration-only-token-1234567890'


@pytest.fixture
def client(monkeypatch):
    # Bounded Windows workers are exercised by test_service, not duplicated here.
    monkeypatch.setattr(service, 'parse_program_bounded', parse_program)
    with TestClient(service.create_app(token=TOKEN), headers={'X-DSL-Token': TOKEN}) as c:
        yield c


@pytest.mark.parametrize('cpu,status', [('sample-cpu-a6', 'passed'), ('sample-cpu-b8', 'failed')])
def test_emitter_api_and_declared_compatibility(client, cpu, status):
    data = dict(modelType='Desktop', name='Integration', components=[
        dict(category='CPU', name='Processor', properties=[dict(name='ModelRef', type='string', value=cpu)]),
        dict(category='Motherboard', name='Board', properties=[dict(name='ModelRef', type='string', value='sample-motherboard-a-ddr5')])])
    source = emit(data)['source']
    identity = dict(documentId='authored.dsl', documentVersion=11, source=source)
    parsed = client.post('/api/v1/parse', json=identity).json()
    assert parsed['status'] == 'parsed' and parsed['documentVersion'] == 11
    request = dict(**identity, computer='Integration', catalogId='starter-json', typeProfileId='starter-types')
    # Initial authoring has no rules: draft success alone is NOT compatibility evidence.
    plain = client.post('/api/v1/validate', json=request).json()
    assert plain['status'] == 'passed' and plain['requirements'] == []
    assert plain['completion']['status'] == 'profile_missing'
    # A text-authored constraint is added through the existing full-language boundary.
    source = source.rstrip()[:-1] + 'Constraints { require Processor.Socket == Board.Socket else "Socket mismatch" } }'
    checked = client.post('/api/v1/validate', json={**request, 'source': source}).json()
    assert checked['status'] == status and checked['requirements'][0]['status'] == status
    span = checked['requirements'][0]['span']
    assert span['source_id'] == 'authored.dsl'
    assert 'require Processor.Socket' in source[span['start']['offset']:span['end']['offset']]
    complete = client.post('/api/v1/validate', json={**request, 'mode':'complete', 'completionProfileId':'illustrative-desktop'}).json()
    assert complete['status'] == 'failed' and complete['stage'] == 'configuration'


def test_unicode_windows_span_matches_textarea():
    source = '// emoji \U0001f600\r\nDesktop "Demo" {\r\n CPU Main { ModelRef: "sample-cpu-a6" }\r\n}'
    component = parse_program(source, source_id='windows.dsl').declarations[0].items[0]
    script = "const w=require(process.argv[1]);const x=JSON.parse(process.argv[2]);const text=x.source.replace(/\\r\\n?/g,'\\n');console.log(JSON.stringify(text.slice(w.textareaOffset(x.source,x.start),w.textareaOffset(x.source,x.end))));"
    args = dict(source=source, start=component.span.start.offset, end=component.span.end.offset)
    result = subprocess.run([NODE, '-e', script, str(WORKSPACE), json.dumps(args)],
                            capture_output=True, text=True, encoding='utf-8', check=True, timeout=10)
    assert json.loads(result.stdout) == 'CPU Main { ModelRef: "sample-cpu-a6" }'


def test_stale_identity_and_export_guards():
    script = r"""
const assert = require('node:assert/strict');
const w = require(process.argv[1]);
assert.equal(w.isCurrentReply({documentId:'A',documentVersion:3},'A',3),true);
for (const reply of [{documentId:'B',documentVersion:3},{documentId:'A',documentVersion:2},{}]) {
  assert.equal(w.isCurrentReply(reply,'A',3),false);
}
const ready={busy:false,authorMode:true,dirty:false,pending:false,ast:{},source:'Desktop "D" {}',generatedSource:'Desktop "D" {}'};
assert.equal(w.canExport(ready),true);
for (const change of [{busy:true},{authorMode:false},{dirty:true},{pending:true},{ast:null},{generatedSource:null},{source:'changed'}]) {
  assert.equal(w.canExport({...ready,...change}),false);
}
"""
    subprocess.run([NODE, '-e', script, str(WORKSPACE)], check=True, capture_output=True, timeout=10)


def test_trailing_line_endings_rejected_by_emitter():
    assert 'error' in emit(draft(name='Name\n'))
    assert 'error' in emit(draft([dict(name='Power', type='number', value='65\n')]))
    assert 'error' in emit(draft([dict(name='Power', type='number', value='65', unit='W\n')]))


# Keep historical examples independent of the current IDE defaults.
pytestmark = [pytestmark, pytest.mark.usefixtures("legacy_resources")]
