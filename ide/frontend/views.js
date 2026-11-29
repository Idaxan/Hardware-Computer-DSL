'use strict';
// Navigation changes visibility only: form nodes and draft state are retained.
(() => {
  const pages = ['builder', 'catalog', 'validation'];
  function renderPage(focus = false) {
    const requested = window.location.hash.slice(2);
    const page = pages.includes(requested) && window.location.hash.startsWith('#/') ? requested : 'builder';
    if (window.location.hash !== '#/' + page) window.history.replaceState(null, '', '#/' + page);
    for (const name of pages) {
      $('view-' + name).hidden = name !== page;
      const link = $('nav-' + name);
      if (name === page) link.setAttribute('aria-current', 'page');
      else link.removeAttribute('aria-current');
    }
    if (focus && !$('workspace').hidden) $(page + '-heading').focus();
    window.viewControls?.();
  }
  window.showView = page => {
    if (!pages.includes(page)) return;
    if (window.location.hash === '#/' + page) renderPage(true);
    else window.location.hash = '#/' + page;
  };
  window.viewControls = () => {
    const project = authorMode
      ? `${$('author-name').value || 'Unnamed computer'} · ${unsavedDraft || componentPending ? 'Unsaved project changes' : 'Editable project'}`
      : 'No editable project open';
    $('edit-status').textContent = project + (catalogDirty ? ' · Unsaved catalog changes' : '');
  };
  window.addEventListener('hashchange', () => renderPage(true));
  renderPage();
  window.viewControls();
})();

// Native dialogs trap focus and support Escape. Closing retains unfinished edits.
if ($('component-dialog')) {
  let pendingRemoval = null;
  window.openEditorDialog = id => {
    const dialog = $(id);
    if (!dialog || dialog.open) return;
    document.querySelectorAll('dialog[open]').forEach(other => other.close());
    dialog.showModal();
  };
  document.querySelectorAll('[data-close-dialog]').forEach(button => {
    button.addEventListener('click', () => $(button.dataset.closeDialog).close());
  });
  $('component-open').onclick = () => window.openEditorDialog('component-dialog');
  $('computer-settings').onclick = () => window.openEditorDialog('computer-dialog');
  window.confirmRemoval = (name, action) => {
    pendingRemoval = action;
    $('confirm-message').textContent = `Remove ${name} from this draft?`;
    window.openEditorDialog('confirm-dialog');
  };
  $('confirm-remove').onclick = () => {
    const action = pendingRemoval;
    $('confirm-dialog').close();
    pendingRemoval = null;
    action?.();
  };
  $('confirm-dialog').addEventListener('close', () => { pendingRemoval = null; });
}
