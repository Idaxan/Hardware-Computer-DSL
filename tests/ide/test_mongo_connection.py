"""Local connection defaults and redacted catalog failure diagnostics."""
import os
from unittest.mock import MagicMock

import pytest
import hardware_dsl_ide.__main__ as launcher
from hardware_dsl_ide.registry import RegistryError, default_registry
from hardware_dsl.catalog.repository import CatalogError


@pytest.mark.parametrize('uri,config,expected', [
    (None, None, 'mongodb://127.0.0.1:27017'),
    ('mongodb://custom:27017', None, 'mongodb://custom:27017'),
    ('', None, ''),
    (None, 'custom.json', None),
])
def test_launcher_local_default_preserves_explicit_configuration(monkeypatch, uri, config, expected):
    for name, value in [('HARDWARE_DSL_MONGO_URI', uri), ('HARDWARE_DSL_IDE_CONFIG', config)]:
        monkeypatch.delenv(name, raising=False)
        if value is not None:
            monkeypatch.setenv(name, value)
    monkeypatch.setattr(launcher, 'preflight', lambda: [])
    assert launcher.main(['--check']) == 0
    assert os.environ.get('HARDWARE_DSL_MONGO_URI') == expected


@pytest.mark.parametrize('failure', [False, True])
def test_read_only_mongo_check_does_not_start_server(monkeypatch, capsys, failure):
    import hardware_dsl_ide.registry as registry_module
    monkeypatch.setenv('HARDWARE_DSL_MONGO_URI', 'mongodb://test-only:27017')
    registry = MagicMock()
    registry.choices.return_value = {'catalogs': [dict(id='json', backend='json'), dict(id='mongo', backend='mongo')]}
    registry.catalog_index.return_value = (None, ['cpu'], 'v1', 'snapshot')
    if failure:
        registry.catalog_index.side_effect = RegistryError('IDE_MONGO_UNREACHABLE', 503)
    monkeypatch.setattr(registry_module, 'default_registry', lambda: registry)
    preflight = MagicMock(side_effect=AssertionError('Must not check occupied server port'))
    token = MagicMock(side_effect=AssertionError('Must not create session token'))
    monkeypatch.setattr(launcher, 'preflight', preflight)
    monkeypatch.setattr(launcher.secrets, 'token_urlsafe', token)
    assert launcher.main(['--check-mongo']) == int(failure)
    registry.catalog_index.assert_called_once_with('mongo')
    output = capsys.readouterr()
    assert ('IDE_MONGO_UNREACHABLE' in output.err) if failure else ('1 products, revision v1' in output.out)


@pytest.mark.parametrize('failure,expected', [
    ('connection', 'IDE_MONGO_UNREACHABLE'),
    ('access', 'IDE_MONGO_ACCESS_FAILED'),
    ('missing', 'IDE_MONGO_REVISION_MISSING'),
    ('invalid', 'IDE_MONGO_SNAPSHOT_INVALID'),
])
def test_browse_and_validation_share_safe_mongo_errors(monkeypatch, failure, expected):
    pymongo = pytest.importorskip('pymongo')
    from pymongo.errors import ConnectionFailure, OperationFailure
    import hardware_dsl.catalog.mongo_repository as mongo
    monkeypatch.delenv('HARDWARE_DSL_IDE_CONFIG', raising=False)
    monkeypatch.setenv('HARDWARE_DSL_MONGO_URI', 'mongodb://test-only:27017')
    monkeypatch.setattr(pymongo, 'MongoClient', MagicMock())
    errors = {
        'connection': ConnectionFailure('private driver details'),
        'access': OperationFailure('private authentication details'),
        'missing': CatalogError('CATALOG_NOT_FOUND', 'private revision'),
        'invalid': CatalogError('CATALOG_INVALID', 'private data'),
    }
    monkeypatch.setattr(mongo, 'export_catalog', MagicMock(side_effect=errors[failure]))
    registry = default_registry()
    for operation in [lambda: registry.catalog_index('complete-desktop-mongo'),
                      lambda: registry.load('complete-desktop-mongo', 'complete-desktop-types', None)]:
        with pytest.raises(RegistryError) as caught:
            operation()
        assert caught.value.code == expected
        assert caught.value.status == 503
        assert 'private' not in str(caught.value)
