"""Bounded catalog editing and insert-only publication; not a domain repository."""
import json
import os
import re
import tempfile
from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
from hashlib import sha256

from pydantic import BaseModel, ConfigDict, Field
from hardware_dsl.catalog.json_repository import JsonCatalogRepository
from hardware_dsl.catalog.repository import CatalogError
from hardware_dsl.catalog.mongo_repository import import_catalog, export_catalog
from hardware_dsl.lexer.tokens import KEYWORDS
from hardware_dsl.validation.property_types import validate_catalog_model

LIMIT = 256 * 1024
REVISION_PATTERN = r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}'


class AdminError(Exception):
    def __init__(self, code, status=422, diagnostics=None):
        self.code, self.status, self.diagnostics = code, status, diagnostics or []
        super().__init__(code)


class ReviewRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')
    catalog_id: str = Field(alias='catalogId', min_length=1, max_length=128)
    snapshot: str = Field(pattern=r'^[a-f0-9]{64}$')
    document: dict
    type_profile_id: str | None = Field(None, alias='typeProfileId', min_length=1, max_length=128)


class PublishRequest(ReviewRequest):
    revision: str = Field(pattern='^'+REVISION_PATTERN+'$')
    reviewed_hash: str = Field(alias='reviewedHash', pattern=r'^[a-f0-9]{64}$')


class MirrorRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')
    revision: str = Field(pattern='^'+REVISION_PATTERN+'$')
    snapshot: str = Field(pattern=r'^[a-f0-9]{64}$')


class ImportRequest(BaseModel):
    model_config = ConfigDict(strict=True, extra='forbid')
    text: str = Field(max_length=LIMIT)


def shape(value, keys):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise AdminError('IDE_CATALOG_SHAPE')


def string(value):
    if not isinstance(value, str):
        raise AdminError('IDE_CATALOG_SHAPE')
    try:
        value.encode('utf-8')
    except UnicodeEncodeError:
        raise AdminError('IDE_INVALID_UNICODE') from None
    return value


def quote(value):
    return json.dumps(string(value), ensure_ascii=False)


def array(value):
    if not isinstance(value, list):
        raise AdminError('IDE_CATALOG_SHAPE')
    return value


def tree(value, depth=0):
    if depth > 16:
        raise AdminError('IDE_CATALOG_DEPTH')
    if isinstance(value, Mapping):
        return dict(kind='object', value=[dict(key=k,node=tree(v,depth+1)) for k,v in value.items()])
    if isinstance(value, (tuple,list)):
        return dict(kind='array', value=[tree(v,depth+1) for v in value])
    if value is None:
        return dict(kind='null',value='')
    if type(value) is bool:
        return dict(kind='boolean',value='true' if value else 'false')
    if isinstance(value,(int,Decimal)):
        return dict(kind='number',value=str(value))
    return dict(kind='string',value=value)


def encode_node(node, count, depth=0):
    count[0] += 1
    if count[0] > 10000 or depth > 16:
        raise AdminError('IDE_CATALOG_COMPLEXITY')
    shape(node,('kind','value'))
    kind, value = node['kind'], node['value']
    if kind == 'object':
        fields, seen = [], set()
        for entry in array(value):
            shape(entry,('key','node')); key=string(entry['key'])
            if key in seen:
                raise AdminError('IDE_CATALOG_DUPLICATE_KEY')
            seen.add(key)
            fields.append(quote(key)+':'+encode_node(entry['node'],count,depth+1))
        return '{'+','.join(fields)+'}'
    if kind == 'array':
        return '['+','.join(encode_node(v,count,depth+1) for v in array(value))+']'
    value=string(value)
    if kind == 'string':
        return quote(value)
    if kind == 'boolean' and value in ('true','false'):
        return value
    if kind == 'null' and value == '':
        return 'null'
    if kind == 'number' and len(value) <= 256 and re.fullmatch(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?',value):
        try:
            number=Decimal(value)
        except InvalidOperation:
            raise AdminError('IDE_CATALOG_VALUE') from None
        if number.is_finite() and abs(number.as_tuple().exponent) <= 1024:
            return value
    raise AdminError('IDE_CATALOG_VALUE')


def serialize(document):
    shape(document,('categories','models'))
    if len(json.dumps(document,ensure_ascii=True).encode()) > LIMIT:
        raise AdminError('IDE_CATALOG_EDITOR_LIMIT',413)
    categories=array(document['categories']); models=array(document['models'])
    if len(categories)>100 or len(models)>200:
        raise AdminError('IDE_CATALOG_EDITOR_LIMIT',413)
    cats=[]
    for category in categories:
        shape(category,('name','description'))
        name=string(category['name'])
        if name in KEYWORDS or not re.fullmatch('[A-Za-z_][A-Za-z0-9_]*',name):
            raise AdminError('IDE_CATALOG_CATEGORY')
        cats.append('{"name":'+quote(name)+',"description":'+quote(category['description'])+'}')
    rows=[]; count=[0]
    for model in models:
        shape(model,('id','name','category','manufacturer','specifications'))
        spec=model['specifications']
        if not isinstance(spec,dict) or spec.get('kind') != 'object':
            raise AdminError('IDE_CATALOG_SPECIFICATIONS')
        fields=[quote(k)+':'+quote(model[k]) for k in ('id','name','category')]
        if model['manufacturer'] is not None:
            fields.append('"manufacturer":'+quote(model['manufacturer']))
        fields.append('"specifications":'+encode_node(spec,count))
        rows.append('{'+','.join(fields)+'}')
    text='{"schema_version":1,"categories":['+','.join(cats)+'],"models":['+','.join(rows)+']}\n'
    if len(text.encode('utf-8'))>LIMIT:
        raise AdminError('IDE_CATALOG_EDITOR_LIMIT',413)
    try:
        repo=JsonCatalogRepository(text)
    except CatalogError as exc:
        raise AdminError(exc.code) from None
    return text,repo


def editor_document(repo,ids):
    if len(ids)>200:
        raise AdminError('IDE_CATALOG_EDITOR_LIMIT',413)
    document=dict(categories=[dict(name=c.name,description=c.description) for c in repo.categories()],models=[
        dict(id=m.id,name=m.name,category=m.category,manufacturer=m.manufacturer,specifications=tree(m.specifications))
        for m in (repo.get_model(i) for i in ids)])
    serialize(document)
    return document


def import_text(payload):
    string(payload.text)
    if len(payload.text.encode('utf-8'))>LIMIT:
        raise AdminError('IDE_CATALOG_EDITOR_LIMIT',413)
    try:
        repo=JsonCatalogRepository(payload.text)
    except CatalogError as exc:
        raise AdminError(exc.code) from None
    return dict(document=editor_document(repo,[m['id'] for m in json.loads(payload.text)['models']]))


def load(registry, catalog_id):
    repo,ids,revision,digest=registry.catalog_index(catalog_id)
    document=editor_document(repo,ids)
    return dict(document=document,catalogId=catalog_id,snapshot=digest,revision=revision)


def review(registry,payload):
    old,ids,_,digest=registry.catalog_index(payload.catalog_id)
    if digest != payload.snapshot:
        raise AdminError('IDE_SNAPSHOT_CHANGED',409)
    text,repo=serialize(payload.document)
    rows=payload.document['models']; new_ids={m['id'] for m in rows}
    if payload.type_profile_id:
        schemas,units=registry.describe_profile(payload.type_profile_id)
        errors=[]
        for row in rows:
            result=validate_catalog_model(repo.get_model(row['id']),schemas,units)
            errors.extend(dict(modelId=row['id'],code=d.code) for d in result.diagnostics)
        if errors:
            raise AdminError('IDE_CATALOG_TYPE_ERRORS',diagnostics=errors)
    return dict(status='reviewed',catalogText=text,reviewedHash=sha256(text.encode()).hexdigest(),
                typeChecked=payload.type_profile_id is not None,
                changes=dict(added=sorted(new_ids-set(ids)),removed=sorted(set(ids)-new_ids),
                             changed=sorted(i for i in new_ids & set(ids) if old.get_model(i)!=repo.get_model(i)),
                             categoriesChanged=old.categories()!=repo.categories()),
                modelCount=len(rows))


def publish(registry,payload):
    if payload.revision.upper() in {'CON','PRN','AUX','NUL',*(f'COM{i}' for i in range(1,10)),*(f'LPT{i}' for i in range(1,10))}:
        raise AdminError('IDE_CATALOG_REVISION_NAME')
    result=review(registry,payload)
    if result['reviewedHash'] != payload.reviewed_hash:
        raise AdminError('IDE_CATALOG_REVIEW_CHANGED',409)
    directory=registry.managed_dir
    directory.mkdir(parents=True,exist_ok=True)
    target=directory/(payload.revision+'.json')
    scratch=None
    try:
        with tempfile.NamedTemporaryFile(dir=directory,suffix='.tmp',delete=False) as file:
            scratch=file.name
            file.write(result['catalogText'].encode('utf-8'));file.flush();os.fsync(file.fileno())
        # Hard-link publishes complete bytes atomically and cannot replace an existing name.
        os.link(scratch,target)
    except FileExistsError:
        raise AdminError('IDE_CATALOG_REVISION_EXISTS',409) from None
    finally:
        if scratch is not None:
            os.unlink(scratch)
    return dict(status='published',catalogId='managed-json-'+payload.revision,
                revision=payload.revision,snapshot=result['reviewedHash'])


def mirror(registry,payload):
    _,_,_,digest=registry.catalog_index('managed-json-'+payload.revision)
    if digest != payload.snapshot:
        raise AdminError('IDE_SNAPSHOT_CHANGED',409)
    text=(registry.managed_dir/(payload.revision+'.json')).read_bytes().decode('utf-8')
    if sha256(text.encode('utf-8')).hexdigest()!=payload.snapshot:
        raise AdminError('IDE_SNAPSHOT_CHANGED',409)
    row=registry.mongo_target()
    from pymongo import MongoClient
    from pymongo.errors import DuplicateKeyError, PyMongoError
    uri=os.environ.get(row['uri_env'])
    if not uri:
        raise AdminError('IDE_MONGO_UNAVAILABLE',503)
    try:
        with MongoClient(uri,timeoutMS=5000) as client:
            collection=client[row['database']][row['collection']]
            revision='managed-'+payload.revision
            try:
                import_catalog(collection,revision,text)
            except DuplicateKeyError:
                if export_catalog(collection,revision)!=text:
                    raise AdminError('IDE_MONGO_REVISION_CONFLICT',409) from None
            if export_catalog(collection,revision)!=text:
                raise AdminError('IDE_MONGO_VERIFICATION_FAILED',409)
    except (PyMongoError,CatalogError):
        raise AdminError('IDE_MONGO_UNAVAILABLE',503) from None
    return dict(status='mirrored',catalogId='managed-mongo-'+payload.revision,snapshot=digest)
