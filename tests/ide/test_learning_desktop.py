"""The documented tutorial publishes only into pytest's temporary repository."""
from pathlib import Path
from fastapi.testclient import TestClient
from hardware_dsl_ide.app import create_app


def test_tutorial_three_choices_and_publication(tmp_path):
    root = Path(__file__).resolve().parents[2]
    token = 'tutorial-test-token-only-1234567890123456'
    payload = dict(documentId='learning-desktop.dsl', documentVersion=1,
                   source=(root/'ide/examples/learning-desktop.dsl').read_text(),
                   computer='LearningDesktop', catalogId='real-json', typeProfileId='real-types',
                   mode='draft', completionProfileId=None, selections={'MemoryChoice':['Standard16']})
    with TestClient(create_app(token=token, published_dir=tmp_path/'published'),
                    headers={'X-DSL-Token':token}) as client:
        response = client.post('/api/v1/computer-models/publish', json={**payload, 'modelId':'learning-desktop', 'modelVersion':1})
        assert response.status_code == 200, response.text
        model = response.json()
        assert len(model['configurationGroups'][0]['options']) == 3
        for option, count in [('Basic8',9),('Standard16',9),('Expanded32',10)]:
            result = client.post('/api/v1/computer-models/learning-desktop/versions/1/validate',
                                 json={'selections':{'MemoryChoice':[option]}}).json()
            assert result['status'] == 'passed', result
            assert len(result['instances']) == count
            assert len(result['requirements']) == 4
            assert result['completion']['status'] == 'profile_missing'
        missing = client.post('/api/v1/validate', json={**payload,'selections':{}}).json()
        assert missing['status'] == 'failed' and missing['stage'] == 'configuration'
        bad_source = payload['source'].replace('MainCPU.Socket == Board.Socket', 'MainCPU.Socket != Board.Socket')
        bad = client.post('/api/v1/validate', json={**payload,'source':bad_source}).json()
        assert bad['status'] == 'failed'
        assert {h['name'] for h in bad['requirements'][0]['hardware']} == {'MainCPU','Board'}


# Keep historical examples independent of the current IDE defaults.
import pytest
pytestmark = pytest.mark.usefixtures("legacy_resources")
