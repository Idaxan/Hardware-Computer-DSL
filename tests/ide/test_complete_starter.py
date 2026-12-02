"""Current defaults and starter use one coherent, editable complete desktop."""
from pathlib import Path
from fastapi.testclient import TestClient
from hardware_dsl_ide.app import create_app
from hardware_dsl_ide.registry import ResourceRegistry
from test_projects import roundtrip

ROOT = Path(__file__).resolve().parents[2]


def test_active_resources_and_editable_starter():
    registry = ResourceRegistry(ROOT / 'data/ide/backend.json')
    choices = registry.choices()
    assert {r['id'] for r in choices['catalogs']} == {'complete-desktop-json', 'complete-desktop-mongo'}
    assert choices['typeProfiles'] == ['complete-desktop-types']
    assert choices['completionProfiles'] == ['real-desktop-v1']
    assert registry.mongo_target()['revision'] == 'complete-desktop-v2'
    token = 'complete-starter-test-only-token-1234567890'
    with TestClient(create_app(token=token, registry=registry), headers={'X-DSL-Token': token}) as client:
        data = client.get('/api/v1/examples/starter').json()
        import json
        reopened = roundtrip(json.dumps(data['project']))
        assert reopened['source'] == data['source']
        settings = data['settings']
        assert settings['selections'] == {'MemoryChoice': ['Standard16']}
        for option in ['Basic8', 'Standard16', 'Expanded32']:
            response = client.post('/api/v1/validate', json={
                **settings, 'documentId': data['documentId'], 'documentVersion': 1,
                'source': reopened['source'], 'computer': data['project']['draft']['name'],
                'selections': {'MemoryChoice': [option]},
            })
            assert response.status_code == 200
            result = response.json()
            assert result['status'] == 'passed' and result['completion']['status'] == 'satisfied'
            assert len(result['instances']) == 8 and len(result['requirements']) == 15
        assert client.get('/api/v1/catalogs/real-json/models').status_code == 404
        assert client.get('/api/v1/catalogs/starter-json/models').status_code == 404


def test_new_managed_revisions_use_complete_desktop_mongo_target(tmp_path):
    import json
    config = json.loads((ROOT / 'data/ide/backend.json').read_text())
    path = tmp_path / 'backend.json'
    path.write_text(json.dumps(config))
    managed = tmp_path / 'managed_catalogs'
    managed.mkdir()
    (managed / 'complete-v2.json').write_text('{}')
    registry = ResourceRegistry(path)
    row = registry._catalogs()['managed-mongo-complete-v2']
    assert row['revision'] == 'managed-complete-v2'
    assert row['database'] == 'hardware_dsl' and row['collection'] == 'catalog_snapshots'
