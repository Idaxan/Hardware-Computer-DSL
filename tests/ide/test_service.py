from concurrent.futures import ThreadPoolExecutor
from threading import Event
import json

import pytest

pytest.importorskip('fastapi')
pytest.importorskip('httpx')
from fastapi.testclient import TestClient
import hardware_dsl_ide.app as service
from hardware_dsl.execution import ExecutionError, ResourceLimitError
from hardware_dsl.parser import parse_program

TOKEN = 'test-only-session-token-not-a-secret-12345'
PAYLOAD = {'documentId': 'example.dsl', 'documentVersion': 7, 'source': 'Desktop "D" {}'}


@pytest.fixture
def client():
    with TestClient(service.create_app(token=TOKEN), headers={'X-DSL-Token': TOKEN}) as client:
        yield client


def test_health_capabilities_and_auth(client):
    assert client.get('/health', headers={'X-DSL-Token': ''}).json()['status'] == 'alive'
    assert client.get('/api/v1/capabilities', headers={'X-DSL-Token': ''}).status_code == 401
    caps = client.get('/api/v1/capabilities').json()
    assert caps['parse'] and caps['validate'] and caps['catalog']
    assert caps['limits']['source_bytes'] == 131072
    assert client.get('/api/v1/capabilities', headers={'Origin': 'https://example.com'}).status_code == 403
    assert client.get('/api/v1/validate').status_code == 405


def test_token_required(monkeypatch):
    monkeypatch.delenv('HARDWARE_DSL_IDE_TOKEN', raising=False)
    with pytest.raises(ValueError):
        service.create_app()


def test_real_bounded_parse_and_exact_numbers(client):
    response = client.post('/api/v1/parse', json={**PAYLOAD, 'source': 'Desktop "D" { CPU C { Count: 12345678901234567890 Price: 1.25 } }'})
    assert response.status_code == 200
    result = response.json()
    assert result['status'] == 'parsed'
    assert result['documentId'] == 'example.dsl' and result['documentVersion'] == 7
    props = result['ast']['declarations'][0]['items'][0]['properties']
    assert props[0]['value']['value'] == {'integer': '12345678901234567890'}
    assert props[1]['value']['value'] == {'decimal': '1.25'}
    assert props[0]['span']['source_id'] == 'example.dsl'


def test_real_syntax_failure(client):
    response = client.post('/api/v1/parse', json={**PAYLOAD, 'source': 'Desktop'})
    result = response.json()
    assert response.status_code == 200 and result['status'] == 'invalid'
    assert result['ast'] is None
    assert result['diagnostics'][0]['span']['start']['line'] == 1


@pytest.mark.parametrize('changes', [
    {'documentVersion': True}, {'documentVersion': '7'}, {'documentVersion': -1},
    {'documentVersion': 2**53}, {'documentId': ''}, {'documentId': 'x'*129},
    {'source': 23}, {'path': 'C:/private/file.dsl'},
])
def test_strict_input(client, changes):
    response = client.post('/api/v1/parse', json={**PAYLOAD, **changes})
    assert response.status_code == 422
    assert response.json()['diagnostics'] == [{'code': 'IDE_REQUEST_INVALID'}]


def test_transport_limits(client):
    assert client.post('/api/v1/parse', content='{}').status_code == 415
    assert client.post('/api/v1/parse', content='{', headers={'Content-Type': 'application/json'}).status_code == 422
    assert client.post('/api/v1/parse', json={**PAYLOAD, 'source': ' '*131073}).status_code == 413
    chunks = (b' ' * 65536 for _ in range(17))
    assert client.post('/api/v1/parse', content=chunks, headers={'Content-Type': 'application/json'}).status_code == 413
    response = client.post('/api/v1/parse', content=json.dumps({**PAYLOAD, 'source': '\ud800'}),
                           headers={'Content-Type': 'application/json'})
    assert response.status_code == 422


@pytest.mark.parametrize('error,status,code', [
    (ExecutionError('EXECUTION_UNAVAILABLE'), 503, 'EXECUTION_UNAVAILABLE'),
    (ResourceLimitError('RESOURCE_TIME_LIMIT', source_id='test'), 504, 'RESOURCE_TIME_LIMIT'),
    (ResourceLimitError('RESOURCE_TOKENS', source_id='test'), 422, 'RESOURCE_TOKENS'),
    (RuntimeError('sensitive detail'), 500, 'IDE_INTERNAL_ERROR'),
])
def test_operational_failures_and_gate_release(client, monkeypatch, error, status, code):
    def fail(*args, **kwargs):
        raise error
    monkeypatch.setattr(service, 'parse_program_bounded', fail)
    response = client.post('/api/v1/parse', json=PAYLOAD)
    assert response.status_code == status
    assert response.json()['diagnostics'] == [{'code': code}]
    assert 'sensitive detail' not in response.text
    monkeypatch.setattr(service, 'parse_program_bounded', parse_program)
    assert client.post('/api/v1/parse', json=PAYLOAD).json()['status'] == 'parsed'


def test_busy_does_not_run_second_parse(client, monkeypatch):
    entered, release = Event(), Event()
    def slow(text, *, source_id):
        entered.set()
        assert release.wait(10)
        return parse_program(text, source_id=source_id)
    monkeypatch.setattr(service, 'parse_program_bounded', slow)
    with ThreadPoolExecutor() as pool:
        first = pool.submit(client.post, '/api/v1/parse', json=PAYLOAD)
        try:
            assert entered.wait(5)
            assert client.post('/api/v1/parse', json=PAYLOAD).status_code == 429
        finally:
            release.set()
        assert first.result(timeout=5).json()['status'] == 'parsed'
