"""Server-owned resource allowlist, independent of client input paths."""
import json
import os
import re
from hashlib import sha256
from pathlib import Path

from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.configuration.completion import load_completion_profiles
from hardware_dsl.domain.type_profile import load_type_profile


class RegistryError(Exception):
    def __init__(self, code, status):
        self.code, self.status = code, status
        super().__init__(code)


def _shape(value, keys):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError('Invalid IDE configuration shape')


def _string(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('IDE configuration requires nonempty strings')


class ResourceRegistry:
    def __init__(self, path):
        self.base = Path(path).resolve().parent
        self.managed_dir = self.base / 'managed_catalogs'
        def pairs(items):
            result = {}
            for key, value in items:
                if key in result:
                    raise ValueError('Duplicate IDE configuration key')
                result[key] = value
            return result
        data = json.loads(Path(path).read_text(encoding='utf-8'), object_pairs_hook=pairs)
        _shape(data, ('schema_version', 'catalogs', 'type_profiles', 'completion_profiles'))
        if type(data['schema_version']) is not int or data['schema_version'] != 1:
            raise ValueError('Unsupported IDE configuration version')
        for section in ('catalogs', 'type_profiles', 'completion_profiles'):
            if not isinstance(data[section], dict):
                raise ValueError('IDE configuration sections must be objects')
            for key in data[section]:
                _string(key)
        for row in data['catalogs'].values():
            if not isinstance(row, dict) or row.get('backend') not in ('json', 'mongo'):
                raise ValueError('Unknown catalog backend')
            _shape(row, ('backend', 'revision', 'path') if row['backend'] == 'json' else
                   ('backend', 'revision', 'uri_env', 'database', 'collection'))
            for value in row.values():
                _string(value)
        for value in data['type_profiles'].values():
            _string(value)
        for row in data['completion_profiles'].values():
            _shape(row, ('path', 'name'))
            for value in row.values():
                _string(value)
        self._data = data
        if any(k.startswith(('managed-json-','managed-mongo-')) for k in data['catalogs']):
            raise ValueError('Managed catalog aliases are reserved for published revisions')

    def mongo_target(self):
        row = self._data['catalogs'].get('complete-desktop-mongo') or self._data['catalogs'].get('real-mongo')
        if not row or row['backend'] != 'mongo':
            raise RegistryError('IDE_MONGO_TARGET_NOT_CONFIGURED',503)
        return dict(row)

    def _catalogs(self):
        rows = dict(self._data['catalogs'])
        for path in sorted(self.managed_dir.glob('*.json')):
            revision = path.stem
            if path.is_symlink() or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}',revision):
                continue
            rows['managed-json-'+revision] = dict(backend='json',revision='managed-'+revision,path=str(path))
            target=self._data['catalogs'].get('complete-desktop-mongo') or self._data['catalogs'].get('real-mongo')
            if target and target['backend']=='mongo':
                rows['managed-mongo-'+revision] = {**target,'revision':'managed-'+revision}
        return rows

    def choices(self):
        return dict(catalogs=[dict(id=k, backend=v['backend'], revision=v['revision'])
                              for k, v in self._catalogs().items()],
                    typeProfiles=list(self._data['type_profiles']),
                    completionProfiles=list(self._data['completion_profiles']))

    def catalog_index(self, catalog_id):
        catalogs=self._catalogs()
        if catalog_id not in catalogs:
            raise RegistryError('IDE_UNKNOWN_RESOURCE', 404)
        row = catalogs[catalog_id]
        try:
            from hardware_dsl.catalog.mongo_repository import MAX_CATALOG_BYTES
            if row['backend'] == 'json':
                with (self.base / row['path']).open('rb') as source:
                    raw = source.read(MAX_CATALOG_BYTES + 1)
                if len(raw) > MAX_CATALOG_BYTES:
                    raise ValueError('Catalog size limit')
                text = raw.decode('utf-8')
            else:
                text = self.mongo_text(row)
            repo = JsonCatalogRepository(text)
            # The validated text supplies enumeration only. Values come from the
            # repository's exact numeric, immutable records, not json.loads floats.
            ids = [model['id'] for model in json.loads(text)['models']]
            return repo, sorted(ids), row['revision'], sha256(text.encode('utf-8')).hexdigest()
        except RegistryError:
            raise
        except Exception:
            raise RegistryError('IDE_RESOURCE_UNAVAILABLE', 503) from None

    def mongo_text(self, row):
        """Read one snapshot, retaining safe actionable infrastructure diagnostics."""
        uri = os.environ.get(row['uri_env'])
        if not uri:
            raise RegistryError('IDE_MONGO_NOT_CONFIGURED', 503)
        try:
            from pymongo import MongoClient
            from pymongo.errors import ConnectionFailure, OperationFailure
        except ImportError:
            raise RegistryError('IDE_MONGO_DRIVER_UNAVAILABLE', 503) from None
        from hardware_dsl.catalog.mongo_repository import export_catalog
        from hardware_dsl.catalog.repository import CatalogError
        try:
            with MongoClient(uri, timeoutMS=5000, serverSelectionTimeoutMS=3000) as client:
                return export_catalog(client[row['database']][row['collection']], row['revision'])
        except ConnectionFailure:
            raise RegistryError('IDE_MONGO_UNREACHABLE', 503) from None
        except OperationFailure:
            raise RegistryError('IDE_MONGO_ACCESS_FAILED', 503) from None
        except CatalogError as exc:
            code = 'IDE_MONGO_REVISION_MISSING' if exc.code == 'CATALOG_NOT_FOUND' else 'IDE_MONGO_SNAPSHOT_INVALID'
            raise RegistryError(code, 503) from None

    def describe_profile(self, profile_id):
        if profile_id not in self._data['type_profiles']:
            raise RegistryError('IDE_UNKNOWN_RESOURCE', 404)
        try:
            return load_type_profile(self.base / self._data['type_profiles'][profile_id])
        except Exception:
            raise RegistryError('IDE_RESOURCE_UNAVAILABLE', 503) from None

    def load(self, catalog_id, types_id, completion_id):
        if catalog_id not in self._catalogs():
            raise RegistryError('IDE_UNKNOWN_RESOURCE',404)
        for key, section in ((types_id, 'type_profiles'),):
            if key not in self._data[section]:
                raise RegistryError('IDE_UNKNOWN_RESOURCE', 404)
        if completion_id is not None and completion_id not in self._data['completion_profiles']:
            raise RegistryError('IDE_UNKNOWN_RESOURCE', 404)
        row = self._catalogs()[catalog_id]
        try:
            if row['backend'] == 'json':
                catalog = JsonCatalogRepository.from_file(self.base / row['path'])
            else:
                catalog = JsonCatalogRepository(self.mongo_text(row))
            schemas, units = load_type_profile(self.base / self._data['type_profiles'][types_id])
            profile = None
            if completion_id is not None:
                selection = self._data['completion_profiles'][completion_id]
                profile = load_completion_profiles(self.base / selection['path'])[selection['name']]
            return catalog, schemas, units, profile, row['revision']
        except RegistryError:
            raise
        except Exception:
            # Catalog/profile paths, credentials and driver topology stay server-side.
            raise RegistryError('IDE_RESOURCE_UNAVAILABLE', 503) from None


def default_registry():
    path = os.environ.get('HARDWARE_DSL_IDE_CONFIG')
    return ResourceRegistry(path or Path(__file__).resolve().parents[2] / 'data/ide/backend.json')
