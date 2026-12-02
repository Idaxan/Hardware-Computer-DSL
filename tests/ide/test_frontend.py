from pathlib import Path
import pytest
pytest.importorskip('fastapi')
pytest.importorskip('httpx')
from fastapi.testclient import TestClient
from hardware_dsl_ide.app import create_app

TOKEN='test-only-frontend-token-123456789012'


@pytest.fixture
def client():
    with TestClient(create_app(token=TOKEN)) as client:
        yield client


def test_static_shell_is_public_and_restricted(client):
    for path,part in [('/','Hardware Studio'),('/ui/app.js','documentVersion'),('/ui/style.css','.cards'),
                      ('/ui/author.js','generate'),('/ui/author-ui.js','download-dsl'),
                      ('/ui/workspace.js','textareaOffset'),('/ui/project.js','hardware-dsl-project'),
                      ('/ui/picker.js','component'),('/ui/picker-ui.js','pickerSnapshot'),
                      ('/ui/config.js','minSelections'),('/ui/config-ui.js','renderConfigEditor'),
                      ('/ui/rules.js','requireLine'),('/ui/rules-ui.js','renderRulesEditor'),
                      ('/ui/catalog-ui.js','renderCatalogEditor'),('/ui/views.js','renderPage'),
                      ('/ui/publish-ui.js','publicationCandidate')]:
        result=client.get(path)
        assert result.status_code==200 and part in result.text
        assert result.headers['cache-control']=='no-store'
        assert "frame-ancestors 'none'" in result.headers['content-security-policy']
        assert TOKEN not in result.text
    assert client.get('/api/v1/examples/starter').status_code==401
    assert client.get('/ui/../../AGENTS.md').status_code!=200


@pytest.mark.parametrize('origin,status',[('http://127.0.0.1:8765',200),('http://localhost:8765',200),('https://evil.example',403),('null',403),('http://localhost:9999',403)])
def test_browser_origin(client,origin,status):
    result=client.get('/api/v1/examples/starter',headers={'Origin':origin,'X-DSL-Token':TOKEN})
    assert result.status_code==status
    if status==200:
        assert result.json()['source']==(Path(__file__).resolve().parents[2]/'ide/examples/complete-desktop.dsl').read_text(encoding='utf-8')


def test_local_origin_still_requires_token(client):
    assert client.get('/api/v1/capabilities',headers={'Origin':'http://127.0.0.1:8765'}).status_code==401


def test_relocated_controls_keep_event_ownership():
    """Delegated author input handlers depend on these ancestor boundaries."""
    from html.parser import HTMLParser

    class Shell(HTMLParser):
        def __init__(self):
            super().__init__()
            self.stack = []
            self.ancestors = {}

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            identifier = attrs.get('id')
            if identifier:
                assert identifier not in self.ancestors, identifier
                self.ancestors[identifier] = [item[1] for item in self.stack]
            if tag not in {'meta', 'link', 'input', 'hr', 'br', 'img'}:
                self.stack.append((tag, identifier))

        def handle_endtag(self, tag):
            assert self.stack and self.stack[-1][0] == tag, tag
            self.stack.pop()

    shell = Shell()
    shell.feed((Path(__file__).resolve().parents[2]/'ide/frontend/index.html').read_text(encoding='utf-8'))
    assert not shell.stack
    for identifier in ('catalog-picker', 'component-form', 'configuration-editor', 'rules-editor', 'author-components'):
        assert 'author-panel' in shell.ancestors[identifier]
    for identifier in ('catalog', 'types', 'catalog-editor', 'validate', 'cards'):
        assert 'workspace' in shell.ancestors[identifier]
        assert 'author-panel' not in shell.ancestors[identifier]
    assert 'component-form' in shell.ancestors['author-properties']
    assert 'catalog-picker' in shell.ancestors['picker-add']
    assert 'view-builder' in shell.ancestors['author-panel']
    assert 'view-catalog' in shell.ancestors['catalog-editor']
    assert 'view-validation' in shell.ancestors['validate']
    assert 'view-validation' in shell.ancestors['types']
    assert not any(x in shell.ancestors['catalog'] for x in ('view-builder', 'view-catalog', 'view-validation'))


def test_view_navigation_keeps_drafts():
    import shutil
    import subprocess
    node = shutil.which('node')
    if node is None:
        pytest.skip('Node required for navigation smoke check')
    root = Path(__file__).resolve().parents[2]
    subprocess.run([node, str(Path(__file__).with_name('views_ui_smoke.cjs')),
                    str(root/'ide/frontend/views.js')], check=True, timeout=10)


def test_confirmed_publication_callbacks():
    import shutil
    import subprocess
    node = shutil.which('node')
    if node is None:
        pytest.skip('Node required for publication UI checks')
    root = Path(__file__).resolve().parents[2]
    subprocess.run([node, str(Path(__file__).with_name('publish_ui_smoke.cjs')),
                    str(root/'ide/frontend/publish-ui.js')], check=True, timeout=10)
