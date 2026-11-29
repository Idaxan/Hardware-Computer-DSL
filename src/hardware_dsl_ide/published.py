"""Immutable, self-contained local publications; no domain rules live here."""
import hashlib
import json
import os
import re
import tempfile
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field
from hardware_dsl.ast import nodes as ast
from hardware_dsl.execution.policy import DEFAULT_POLICY
from .models import ValidateRequest, project
from .registry import ResourceRegistry, RegistryError
from .validation import validate

FILE_LIMIT = 16 * 1024 * 1024
SLUG = r'^[a-z0-9][a-z0-9-]{0,63}$'


class PublicationError(Exception):
    def __init__(self, code, status=422, details=None):
        self.code, self.status, self.details = code, status, details
        super().__init__(code)


class PublishRequest(ValidateRequest):
    model_id: str = Field(alias='modelId', pattern=SLUG)
    model_version: int = Field(alias='modelVersion', ge=1, le=1000000)


class SelectionRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')
    selections: dict[str, list[str]] = Field(default_factory=dict)


def encoded(value):
    return json.dumps(project(value), ensure_ascii=True, indent=2).encode('utf-8')


def bounded_read(path):
    with Path(path).open('rb') as stream:
        data = stream.read(FILE_LIMIT + 1)
    if len(data) > FILE_LIMIT:
        raise PublicationError('MODEL_ARTIFACT_LIMIT', 413)
    return data


def value(node):
    if isinstance(node, ast.NumberLiteral):
        return {'value': str(node.value), 'unit': node.unit.text} if node.unit else project(node.value)
    if isinstance(node, (ast.StringLiteral, ast.BooleanLiteral)):
        return node.value
    if isinstance(node, ast.NullLiteral):
        return None
    if isinstance(node, ast.ArrayValue):
        return [value(item) for item in node.items]
    if isinstance(node, ast.ObjectValue):
        return {getattr(e.key, 'text', None) or e.key.value: value(e.value) for e in node.entries}
    raise PublicationError('MODEL_UNSUPPORTED_VALUE')


def properties(items):
    return {p.name.text: value(p.value) for p in items if isinstance(p, ast.Property)}


def definition(program, name):
    matches = [n for n in program.declarations if isinstance(n, ast.ComputerModel) and n.name.value == name]
    if len(matches) != 1:
        raise PublicationError('MODEL_COMPUTER_NOT_UNIQUE')
    model = matches[0]
    fixed, groups = [], []
    def component(props, **extra):
        return dict(productId=props.get('ModelRef'), quantity=props.get('Quantity', 1),
                    instancePrefix=props.get('InstancePrefix'), properties=props, **extra)
    for item in model.items:
        if isinstance(item, ast.ComponentDeclaration):
            fixed.append(component(properties(item.properties), instanceName=item.name.text, category=item.category.text))
        elif isinstance(item, ast.ConfigurationGroup):
            props = properties(item.items)
            options = []
            for option in item.items:
                if isinstance(option, ast.ConfigurationOption):
                    fields = properties(option.properties)
                    bundle = fields.get('Components', [fields])
                    options.append(dict(id=option.name.text, components=[component(entry) for entry in bundle], properties=fields))
            groups.append(dict(id=item.name.text, minSelections=props.get('minSelections', 1),
                               maxSelections=props.get('maxSelections', 1), options=options))
    return dict(name=name, modelType=model.model_type, fixedComponents=fixed, configurationGroups=groups)


class PublishedModels:
    def __init__(self, root):
        self.root = Path(root).resolve()

    def location(self, model_id, version):
        if not re.fullmatch(SLUG, model_id) or type(version) is not int or not 1 <= version <= 1000000:
            raise PublicationError('MODEL_ID_INVALID')
        target = self.root / model_id / f'v{version}'
        if target.resolve() != target:
            raise PublicationError('MODEL_PATH_INVALID')
        return target

    def versions(self, model_id):
        parent = self.location(model_id, 1).parent
        versions = sorted(int(p.name[1:]) for p in parent.glob('v*')
                          if p.is_dir() and not p.is_symlink() and re.fullmatch(r'v[1-9][0-9]{0,6}', p.name))
        return dict(apiVersion=1, id=model_id, versions=versions)

    def load(self, model_id, version):
        folder = self.location(model_id, version)
        if not folder.exists():
            raise PublicationError('MODEL_NOT_FOUND', 404)
        try:
            if (folder/'manifest.json').is_symlink():
                raise ValueError('Symlink')
            manifest = json.loads(bounded_read(folder/'manifest.json'))
            assert manifest['id'] == model_id and manifest['version'] == version
            expected = {'model.dsl', 'catalog.json', 'types.json', 'backend.json', 'definition.json'}
            if manifest['completionProfileId'] is not None:
                expected.add('completion.json')
            assert set(manifest['sha256']) == expected
            for name, digest in manifest['sha256'].items():
                path = folder/name
                assert not path.is_symlink()
                assert hashlib.sha256(bounded_read(path)).hexdigest() == digest
            return folder, manifest
        except Exception:
            raise PublicationError('MODEL_INTEGRITY_FAILURE', 409) from None

    def get(self, model_id, version):
        folder, manifest = self.load(model_id, version)
        view = json.loads(bounded_read(folder/'definition.json'))
        entries = view['fixedComponents'] + [c for g in view['configurationGroups'] for o in g['options'] for c in o['components']]
        repo, _, _, _ = ResourceRegistry(folder/'backend.json').catalog_index('publication-catalog')
        products = {id_: project(repo.get_model(id_)) for id_ in sorted({c['productId'] for c in entries if c['productId']})}
        return dict(apiVersion=1, **{k: v for k, v in manifest.items() if k != 'sha256'},
                    **view, products=products)

    def publish(self, request, registry, parser):
        if len(request.source.encode('utf-8')) > DEFAULT_POLICY.source_bytes:
            raise PublicationError('IDE_SOURCE_LIMIT', 413)
        destination = self.location(request.model_id, request.model_version)
        if destination.exists():
            raise PublicationError('MODEL_VERSION_EXISTS', 409)
        # Only the server-owned allowlist supplies file paths, never a request field.
        catalogs = registry._catalogs()
        if request.catalog_id not in catalogs or request.type_profile_id not in registry._data['type_profiles']:
            raise RegistryError('IDE_UNKNOWN_RESOURCE', 404)
        catalog = catalogs[request.catalog_id]
        if catalog['backend'] != 'json':
            raise PublicationError('MODEL_JSON_CATALOG_REQUIRED')
        files = {'model.dsl': request.source.encode('utf-8'),
                 'catalog.json': bounded_read(registry.base/catalog['path']),
                 'types.json': bounded_read(registry.base/registry._data['type_profiles'][request.type_profile_id])}
        configuration = dict(schema_version=1, catalogs={'publication-catalog': dict(backend='json', path='catalog.json', revision=catalog['revision'])},
                             type_profiles={'publication-types': 'types.json'}, completion_profiles={})
        if request.completion_profile_id:
            row = registry._data['completion_profiles'].get(request.completion_profile_id)
            if row is None:
                raise RegistryError('IDE_UNKNOWN_RESOURCE', 404)
            files['completion.json'] = bounded_read(registry.base/row['path'])
            configuration['completion_profiles']['publication-completion'] = dict(path='completion.json', name=row['name'])
        files['backend.json'] = encoded(configuration)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='.publication-', dir=destination.parent) as stage:
            stage = Path(stage)
            for name, content in files.items():
                (stage/name).write_bytes(content)
            pinned = ResourceRegistry(stage/'backend.json')
            program = parser(request.source, source_id=f'{request.model_id}/v{request.model_version}/model.dsl')
            payload = self.payload(request.computer, request.mode, request.selections, bool(request.completion_profile_id))
            report = validate(program, payload, pinned)
            if report['status'] != 'passed':
                raise PublicationError('MODEL_PUBLICATION_REJECTED', 422, project(report))
            files['definition.json'] = encoded(definition(program, request.computer))
            (stage/'definition.json').write_bytes(files['definition.json'])
            manifest = dict(id=request.model_id, version=request.model_version, computer=request.computer,
                            catalogId=request.catalog_id, catalogRevision=catalog['revision'],
                            catalogSnapshot=hashlib.sha256(files['catalog.json']).hexdigest(),
                            typeProfileId=request.type_profile_id, completionProfileId=request.completion_profile_id,
                            mode=request.mode, exampleSelections=request.selections,
                            publicationCheck=project(report),
                            sha256={name: hashlib.sha256(data).hexdigest() for name, data in files.items()})
            (stage/'manifest.json').write_bytes(encoded(manifest))
            try:
                os.rename(stage, destination)
            except OSError:
                if destination.exists():
                    raise PublicationError('MODEL_VERSION_EXISTS', 409) from None
                raise
        return self.get(request.model_id, request.model_version)

    @staticmethod
    def payload(computer, mode, selections, completion):
        return ValidateRequest(documentId='publication.dsl', documentVersion=1, source='', computer=computer,
                               catalogId='publication-catalog', typeProfileId='publication-types',
                               completionProfileId='publication-completion' if completion else None,
                               mode=mode, selections=selections)

    def validate(self, model_id, version, selections, parser):
        folder, manifest = self.load(model_id, version)
        source = bounded_read(folder/'model.dsl').decode('utf-8')
        program = parser(source, source_id=f'{model_id}/v{version}/model.dsl')
        report = validate(program, self.payload(manifest['computer'], manifest['mode'], selections,
                                               bool(manifest['completionProfileId'])), ResourceRegistry(folder/'backend.json'))
        report.update(catalogId=manifest['catalogId'], typeProfileId=manifest['typeProfileId'],
                      completionProfileId=manifest['completionProfileId'])
        return dict(apiVersion=1, id=model_id, version=version, catalogSnapshot=manifest['catalogSnapshot'],
                    **project(report), commerce=dict(readyForCheckout=False, pricingStatus='not_checked', inventoryStatus='not_checked'))
