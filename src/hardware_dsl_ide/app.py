"""Authenticated local parse/validation adapter; resources are server configured."""
from dataclasses import asdict
import json
import os
import secrets
from pathlib import Path
from threading import Lock

from fastapi import FastAPI, Request, Query
from fastapi.exceptions import RequestValidationError
from starlette.responses import JSONResponse, FileResponse
from starlette.concurrency import run_in_threadpool

from hardware_dsl.execution import parse_program_bounded, ExecutionError, ResourceLimitError
from hardware_dsl.execution.policy import DEFAULT_POLICY
from hardware_dsl.parser import DSLParseError, ParserAmbiguityError, ParserResourceError
from .models import ParseRequest, ValidateRequest, project
from .registry import default_registry, RegistryError
from .validation import validate
from .browsing import browse, profile_description
from . import catalog_admin, published

MAX_BODY_BYTES = 1024 * 1024
LOCAL_ORIGINS = {b'http://127.0.0.1:8765', b'http://localhost:8765'}
PUBLIC_PATHS = {'/ui/publish-ui.js', '/ui/views.js', '/ui/catalog-ui.js', '/ui/rules.js', '/ui/rules-ui.js', '/ui/config.js', '/ui/config-ui.js', '/health', '/', '/ui/app.js', '/ui/style.css', '/ui/author.js', '/ui/author-ui.js', '/ui/workspace.js', '/ui/project.js', '/ui/picker.js', '/ui/picker-ui.js'}


def failure(code, status, **metadata):
    return JSONResponse(dict(apiVersion=1, status='error', diagnostics=[dict(code=code)], **metadata), status_code=status)


class LocalBoundary:
    """Authenticate before reading; cap actual streamed body, not just Content-Length."""
    def __init__(self, app, token):
        self.app, self.token = app, token.encode('utf-8')

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        headers = dict(scope['headers'])
        response = None
        if b'origin' in headers and headers[b'origin'] not in LOCAL_ORIGINS:
            response = failure('IDE_ORIGIN_REJECTED', 403)
        elif scope['path'] not in PUBLIC_PATHS and not secrets.compare_digest(headers.get(b'x-dsl-token', b''), self.token):
            response = failure('IDE_UNAUTHORIZED', 401)
        elif scope['method'] == 'POST' and headers.get(b'content-type', b'').split(b';')[0].strip().lower() != b'application/json':
            response = failure('IDE_JSON_REQUIRED', 415)
        if response is not None:
            return await response(scope, receive, send)
        body = bytearray()
        while True:
            message = await receive()
            if message['type'] == 'http.disconnect':
                return
            chunk = message.get('body', b'')
            if len(body) + len(chunk) > MAX_BODY_BYTES:
                return await failure('IDE_BODY_LIMIT', 413)(scope, receive, send)
            body.extend(chunk)
            if not message.get('more_body', False):
                break
        delivered = False
        async def replay():
            nonlocal delivered
            if delivered:
                return await receive()
            delivered = True
            return {'type': 'http.request', 'body': bytes(body), 'more_body': False}
        await self.app(scope, replay, send)


def create_app(*, token=None, registry=None, published_dir=None):
    token = token if token is not None else os.environ.get('HARDWARE_DSL_IDE_TOKEN', '')
    if not isinstance(token, str) or len(token) < 32 or not token.isascii():
        raise ValueError('Set HARDWARE_DSL_IDE_TOKEN to at least 32 ASCII characters')
    app = FastAPI(title='Hardware DSL IDE bridge', version='0.1.0', docs_url=None, redoc_url=None)
    app.add_middleware(LocalBoundary, token=token)
    gate = Lock()
    registry = registry if registry is not None else default_registry()
    root = Path(__file__).resolve().parents[2]
    publications = published.PublishedModels(published_dir or root/'data/published_models')

    def asset(name, media_type):
        return FileResponse(root / 'ide/frontend' / name, media_type=media_type,
                            headers={'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff',
                                     'Content-Security-Policy': "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"})

    @app.get('/', include_in_schema=False)
    def home():
        return asset('index.html', 'text/html')

    @app.get('/ui/publish-ui.js', include_in_schema=False)
    def publication_ui():
        return asset('publish-ui.js', 'text/javascript')

    @app.get('/ui/views.js', include_in_schema=False)
    def workspace_views():
        return asset('views.js', 'text/javascript')

    @app.get('/ui/app.js', include_in_schema=False)
    def javascript():
        return asset('app.js', 'text/javascript')

    @app.get('/ui/style.css', include_in_schema=False)
    def stylesheet():
        return asset('style.css', 'text/css')

    @app.get('/ui/picker.js', include_in_schema=False)
    def picker_core():
        return asset('picker.js', 'text/javascript')

    @app.get('/ui/picker-ui.js', include_in_schema=False)
    def picker_ui():
        return asset('picker-ui.js', 'text/javascript')

    @app.get('/ui/config.js', include_in_schema=False)
    def config_core():
        return asset('config.js', 'text/javascript')

    @app.get('/ui/config-ui.js', include_in_schema=False)
    def config_ui():
        return asset('config-ui.js', 'text/javascript')

    @app.get('/ui/rules.js', include_in_schema=False)
    def rules_core():
        return asset('rules.js', 'text/javascript')

    @app.get('/ui/rules-ui.js', include_in_schema=False)
    def rules_ui():
        return asset('rules-ui.js', 'text/javascript')

    @app.get('/ui/catalog-ui.js', include_in_schema=False)
    def catalog_editor_ui():
        return asset('catalog-ui.js', 'text/javascript')

    @app.get('/ui/project.js', include_in_schema=False)
    def project_codec():
        return asset('project.js', 'text/javascript')

    @app.get('/ui/workspace.js', include_in_schema=False)
    def workspace_guards():
        return asset('workspace.js', 'text/javascript')

    @app.get('/ui/author.js', include_in_schema=False)
    def author_generator():
        return asset('author.js', 'text/javascript')

    @app.get('/ui/author-ui.js', include_in_schema=False)
    def author_ui():
        return asset('author-ui.js', 'text/javascript')

    @app.get('/api/v1/examples/starter')
    def starter():
        return {
            'documentId': 'complete-desktop.dsl',
            'source': (root / 'ide/examples/complete-desktop.dsl').read_text(encoding='utf-8'),
            'project': json.loads((root / 'ide/examples/complete-desktop.hardware-project.json').read_text(encoding='utf-8')),
            'settings': dict(catalogId='complete-desktop-json', typeProfileId='complete-desktop-types',
                             completionProfileId='real-desktop-v1', mode='complete',
                             selections={'MemoryChoice': ['Standard16']}),
        }

    @app.exception_handler(RequestValidationError)
    async def request_error(request: Request, exc):
        # No request body/source/token echoes in validation errors.
        return failure('IDE_REQUEST_INVALID', 422)

    @app.get('/health')
    def health():
        return {'apiVersion': 1, 'status': 'alive'}

    @app.get('/api/v1/capabilities')
    def capabilities():
        return {'apiVersion': 1, 'parse': os.name == 'nt', 'validate': os.name == 'nt',
                'catalog': True, 'visualEditing': True, 'visualViewer': True,
                'authoringScope': 'new-computer-fixed-components-configurations-guided-rules',
                'catalogManagement': True, 'catalogEditorBytes': catalog_admin.LIMIT, 'parser': 'bounded-windows',
                'publishedModels': True, 'publicationCatalogBackends': ['json'],
                'maxConcurrentParses': 1, 'maxRequestBytes': MAX_BODY_BYTES,
                'limits': asdict(DEFAULT_POLICY), 'validationOptions': registry.choices(),
                'maxConcurrentRequests': 1}

    async def read_catalog(operation):
        if not gate.acquire(blocking=False):
            return failure('IDE_BUSY', 429)
        def work():
            try:
                return JSONResponse(project(operation()))
            except RegistryError as exc:
                return failure(exc.code, exc.status)
            except published.PublicationError as exc:
                return JSONResponse(dict(status='error', diagnostics=[dict(code=exc.code)], details=exc.details), status_code=exc.status)
            except DSLParseError as exc:
                return JSONResponse(dict(status='invalid', stage='parse', diagnostics=[project(exc.diagnostic)]), status_code=422)
            except ResourceLimitError as exc:
                return failure(exc.code, 429 if exc.code == 'RESOURCE_BUSY' else 504 if exc.code == 'RESOURCE_TIME_LIMIT' else 422)
            except ExecutionError as exc:
                return failure(exc.code, 503)
            except catalog_admin.AdminError as exc:
                return JSONResponse(dict(status='error',diagnostics=[dict(code=exc.code)],details=exc.diagnostics),status_code=exc.status)
            except Exception:
                return failure('IDE_INTERNAL_ERROR', 500)
            finally:
                gate.release()
        return await run_in_threadpool(work)

    @app.get('/api/v1/catalogs/{catalog_id}/categories')
    async def categories(catalog_id: str):
        return await read_catalog(lambda: browse(registry, catalog_id, kind='categories'))

    @app.post('/api/v1/computer-models/publish')
    async def publish_computer(payload: published.PublishRequest):
        return await read_catalog(lambda: publications.publish(payload, registry, parse_program_bounded))

    @app.get('/api/v1/computer-models/{model_id}/versions')
    async def computer_versions(model_id: str):
        return await read_catalog(lambda: publications.versions(model_id))

    @app.get('/api/v1/computer-models/{model_id}/versions/{model_version}')
    async def published_computer(model_id: str, model_version: int):
        return await read_catalog(lambda: publications.get(model_id, model_version))

    @app.post('/api/v1/computer-models/{model_id}/versions/{model_version}/validate')
    async def validate_published_computer(model_id: str, model_version: int, payload: published.SelectionRequest):
        return await read_catalog(lambda: publications.validate(model_id, model_version, payload.selections, parse_program_bounded))

    @app.get('/api/v1/catalog-editor/{catalog_id}')
    async def catalog_edit(catalog_id: str):
        return await read_catalog(lambda: catalog_admin.load(registry,catalog_id))

    @app.post('/api/v1/catalog-editor/review')
    async def catalog_review(payload: catalog_admin.ReviewRequest):
        return await read_catalog(lambda: catalog_admin.review(registry,payload))

    @app.post('/api/v1/catalog-editor/import')
    async def catalog_import(payload: catalog_admin.ImportRequest):
        return await read_catalog(lambda: catalog_admin.import_text(payload))

    @app.post('/api/v1/catalog-editor/publish')
    async def catalog_publish(payload: catalog_admin.PublishRequest):
        return await read_catalog(lambda: catalog_admin.publish(registry,payload))

    @app.post('/api/v1/catalog-editor/mirror')
    async def catalog_mirror(payload: catalog_admin.MirrorRequest):
        return await read_catalog(lambda: catalog_admin.mirror(registry,payload))

    @app.get('/api/v1/catalogs/{catalog_id}/models')
    async def models(catalog_id: str, category: str | None = Query(None, max_length=256),
                     q: str = Query('', max_length=256), offset: int = Query(0, ge=0),
                     limit: int = Query(20, ge=1, le=100), snapshot: str | None = Query(None, pattern='^[a-f0-9]{64}$')):
        return await read_catalog(lambda: browse(registry, catalog_id, kind='models', category=category,
                                                q=q, offset=offset, limit=limit, snapshot=snapshot))

    @app.get('/api/v1/catalogs/{catalog_id}/model')
    async def model(catalog_id: str, modelId: str = Query(..., min_length=1, max_length=1024),
                    snapshot: str | None = Query(None, pattern='^[a-f0-9]{64}$')):
        return await read_catalog(lambda: browse(registry, catalog_id, kind='model', model_id=modelId, snapshot=snapshot))

    @app.get('/api/v1/type-profiles/{profile_id}')
    async def type_profile(profile_id: str, category: str | None = Query(None, max_length=256)):
        return await read_catalog(lambda: profile_description(registry, profile_id, category))

    @app.post('/api/v1/parse')
    async def parse(payload: ParseRequest):
        return await dispatch(payload, False)

    @app.post('/api/v1/validate')
    async def validation(payload: ValidateRequest):
        return await dispatch(payload, True)

    async def dispatch(payload, semantic):
        metadata = dict(documentId=payload.document_id, documentVersion=payload.document_version)
        try:
            size = len(payload.source.encode('utf-8'))
            payload.document_id.encode('utf-8')
        except UnicodeEncodeError:
            return failure('IDE_INVALID_UNICODE', 422)
        if size > DEFAULT_POLICY.source_bytes:
            return failure('IDE_SOURCE_LIMIT', 413, **metadata)
        if os.name != 'nt':
            return failure('IDE_BOUNDED_PARSER_UNAVAILABLE', 503, **metadata)
        if not gate.acquire(blocking=False):
            return failure('IDE_BUSY', 429, **metadata)
        def work():
            try:
                program = parse_program_bounded(payload.source, source_id=payload.document_id)
                if semantic:
                    return JSONResponse(dict(apiVersion=1, **metadata, **project(validate(program, payload, registry))))
                # Render within the gate; release only when work actually ends, even
                # if the HTTP caller disconnects or its task is cancelled.
                return JSONResponse(dict(apiVersion=1, status='parsed', **metadata,
                                         ast=project(program), diagnostics=[]))
            except DSLParseError as exc:
                return JSONResponse(dict(apiVersion=1, status='invalid', stage='parse', **metadata,
                                         ast=None, diagnostics=[project(exc.diagnostic)]))
            except ResourceLimitError as exc:
                status = 429 if exc.code == 'RESOURCE_BUSY' else 504 if exc.code == 'RESOURCE_TIME_LIMIT' else 422
                return failure(exc.code, status, **metadata)
            except ExecutionError as exc:
                return failure(exc.code, 503, **metadata)
            except RegistryError as exc:
                return failure(exc.code, exc.status, **metadata)
            except (ParserAmbiguityError, ParserResourceError, RecursionError, MemoryError):
                return failure('IDE_PARSER_FAILURE', 500, **metadata)
            except Exception:
                return failure('IDE_INTERNAL_ERROR', 500, **metadata)
            finally:
                gate.release()
        return await run_in_threadpool(work)

    return app
