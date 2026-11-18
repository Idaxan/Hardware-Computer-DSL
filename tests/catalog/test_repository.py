import json
from decimal import Decimal
from pathlib import Path

import pytest

from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.catalog.repository import CatalogError

FIXTURE = Path(__file__).parents[1] / 'fixtures/catalog/demo_catalog.json'


def test_file_lookup_and_immutable_decimal_data():
    repo = JsonCatalogRepository.from_file(FIXTURE)
    cpu = repo.get_model('cpu-demo')
    assert cpu.id == 'cpu-demo' and cpu.category == 'CPU'
    assert cpu.specifications['Price'] == Decimal('100.25')
    assert isinstance(cpu.specifications['Price'], Decimal)
    assert repo.get_model('CPU-DEMO') is None
    assert repo.get_category('Accelerator').name == 'Accelerator'
    assert repo.get_category('accelerator') is None
    assert len(repo.categories()) == 4
    with pytest.raises(TypeError):
        cpu.specifications['TDP']['value'] = 0
    assert repo.get_model('ram-demo').specifications['Standards'] == ('ExampleDDR',)


@pytest.mark.parametrize('change,code', [
    (lambda d: d.update(schema_version=True), 'CATALOG_VERSION'),
    (lambda d: d.update(schema_version=2), 'CATALOG_VERSION'),
    (lambda d: d.update(extra=1), 'CATALOG_SHAPE'),
    (lambda d: d.update(models={}), 'CATALOG_SHAPE'),
    (lambda d: d['models'].append(d['models'][0]), 'CATALOG_DUPLICATE_ID'),
    (lambda d: d['categories'].append(d['categories'][0]), 'CATALOG_DUPLICATE_CATEGORY'),
    (lambda d: d['models'][0].update(category='Unregistered'), 'CATALOG_UNKNOWN_CATEGORY'),
    (lambda d: d['models'][0].update(id=''), 'CATALOG_SHAPE'),
    (lambda d: d['models'][0].update(specifications=[]), 'CATALOG_SHAPE'),
    (lambda d: d['models'][0].update(manufacturer=3), 'CATALOG_SHAPE'),
])
def test_bad_catalog_records(change, code):
    data = json.loads(FIXTURE.read_text())
    change(data)
    with pytest.raises(CatalogError) as error:
        JsonCatalogRepository(json.dumps(data))
    assert error.value.code == code


@pytest.mark.parametrize('text,code', [
    ('{"schema_version":1,"schema_version":1}', 'CATALOG_DUPLICATE_KEY'),
    ('{"x":NaN}', 'CATALOG_INVALID_JSON'),
    ('{', 'CATALOG_INVALID_JSON'),
])
def test_bad_json(text, code):
    with pytest.raises(CatalogError) as error:
        JsonCatalogRepository(text)
    assert error.value.code == code
