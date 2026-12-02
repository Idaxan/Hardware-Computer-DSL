'use strict';
// Form drafts are deliberately separate from the engine's source-oriented AST.
let authorDraft = {modelType: 'Desktop', name: 'MyComputer', components: []};
let authorMode = false, authorDirty = true, unsavedDraft = false;
let editingComponent = null, componentPending = false, generatedSource = null;

function exportReady() {
  return DSLWorkspace.canExport({busy, authorMode, dirty: authorDirty,
    pending: componentPending, ast, source, generatedSource});
}

window.authorControls = () => {
  $('download-dsl').disabled = !exportReady();
  $('save-project').disabled = busy || !authorMode || componentPending;
  if (authorMode && (authorDirty || componentPending)) $('validate').disabled = true;
};

function dirtyAuthor() {
  authorDirty = true;
  unsavedDraft = true;
  invalidate();
  notice('Draft changed. Finish any pending component form, then Apply draft before validation or download.');
  controls();
}

function propertyRow(property = {name: '', type: 'string', value: '', unit: ''}) {
  const row = el('div', undefined, 'author-property');
  const name = el('input'), type = el('select'), value = el('textarea'), unit = el('input');
  value.className = 'property-value'; value.rows = 1;
  name.setAttribute('aria-label', 'Property name'); name.placeholder = 'Property name'; name.value = property.name;
  type.setAttribute('aria-label', 'Property type');
  for (const kind of ['string', 'number', 'boolean', 'null']) type.append(new Option(kind, kind));
  type.value = property.type;
  value.setAttribute('aria-label', 'Property value'); value.placeholder = 'Value'; value.value = property.value;
  unit.setAttribute('aria-label', 'Property unit'); unit.placeholder = 'Unit (number only)'; unit.value = property.unit || '';
  const remove = el('button', 'Remove property'); remove.type = 'button';
  remove.onclick = () => { row.remove(); componentPending = true; dirtyAuthor(); };
  row.append(name, type, value, unit, remove);
  // Record roles rather than inferring meaning from user-provided property names.
  row.fields = {name, type, value, unit};
  $('author-properties').append(row);
  bindFieldCheck(name,identifierError);
  bindFieldCheck(value,v=>{try{DSLAuthor.scalar({type:type.value,value:v,unit:unit.value});return name.value==='ModelRef'?requiredText(v):'';}catch(error){return error.message;}});
  bindFieldCheck(unit,v=>v&&(type.value!=='number')?'Units apply only to number properties.':v?identifierError(v):'');
}

function clearComponent() {
  editingComponent = null;
  componentPending = false;
  $('component-name').value = '';
  $('component-category').value = '';
  fieldFeedback($('component-name'));fieldFeedback($('component-category'));
  $('author-properties').replaceChildren();
  $('component-action').textContent = 'Add component';
}

function renderDraftList() {
  window.renderConfigEditor?.();
  window.renderRulesEditor?.();
  $('author-components').replaceChildren();
  authorDraft.components.forEach((component, index) => {
    const row = el('div', undefined, 'author-component');
    row.append(el('strong', `${component.category} · ${component.name}`));
    const edit = el('button', 'Edit'), remove = el('button', 'Remove');
    edit.onclick = () => {
      if (componentPending) { notice('Save or discard the current component form first.', true); return; }
      editingComponent = index;
      $('component-name').value = component.name;
      $('component-category').value = component.category;
      $('author-properties').replaceChildren();
      component.properties.forEach(propertyRow);
      $('component-action').textContent = 'Save component';
      window.openEditorDialog?.('component-dialog');
    };
    remove.onclick = () => {
      if (componentPending) { notice('Save or discard the current component form first.', true); return; }
      const removeComponent = () => {
        if (busy || componentPending || authorDraft.components[index] !== component) return;
        authorDraft.components.splice(index, 1);
        clearComponent(); renderDraftList(); dirtyAuthor();
      };
      if (window.confirmRemoval) window.confirmRemoval(component.name, removeComponent);
      else removeComponent();
    };
    row.append(edit, remove); $('author-components').append(row);
  });
}

$('author-open').onclick = () => {
  window.showView?.('builder');
  authorMode = true;
  $('author-panel').hidden = false;
  authorDirty = true;
  generatedSource = null;
  invalidate(); controls();
  notice('Authoring a separate draft. Imported source is not converted or overwritten. Apply to preview it.');
  window.openEditorDialog?.('computer-dialog');
};

window.leaveAuthor = () => {
  authorMode = false;
  $('author-panel').hidden = true;
  controls();
};

$('author-panel').addEventListener('input', event => {
  if (event.target.closest('#catalog-picker, #configuration-editor, #rules-editor')) return; // These panels own their input handling.
  if (event.target.closest('#component-form')) componentPending = true;
  dirtyAuthor();
});
$('add-property').onclick = () => { propertyRow(); componentPending = true; dirtyAuthor(); };
$('add-modelref').onclick = () => {
  propertyRow({name: 'ModelRef', type: 'string', value: '', unit: ''});
  componentPending = true; dirtyAuthor();
};
$('discard-component').onclick = () => { clearComponent(); controls(); $('component-dialog')?.close(); notice('Component form discarded. Apply draft to refresh the preview.'); };
$('component-form').onsubmit = event => {
  event.preventDefault();
  try {
    const invalid=[];
    for(const id of ['component-category','component-name'])if(!checkField($(id),identifierError))invalid.push($(id));
    const name=$('component-name');
    if(authorDraft.components.some((c,i)=>i!==editingComponent&&c.name===name.value)){fieldFeedback(name,'Component names must be unique.');invalid.push(name);}
    for(const row of $('author-properties').children){
      const f=row.fields;
      if(!checkField(f.name,identifierError))invalid.push(f.name);
      if(!checkField(f.value,v=>{try{DSLAuthor.scalar({type:f.type.value,value:v,unit:f.unit.value});return f.name.value==='ModelRef'?requiredText(v):'';}catch(error){return error.message;}}))invalid.push(f.value);
      if(f.unit.value&&f.type.value!=='number'){fieldFeedback(f.unit,'Units apply only to number properties.');invalid.push(f.unit);}
    }
    if(invalid.length){invalid[0].focus();throw new Error('Correct the highlighted component fields.');}
    const component = {
      category: $('component-category').value,
      name: $('component-name').value,
      properties: [...$('author-properties').children].map(row => {
        const f = row.fields;
        if (f.type.value !== 'number' && f.unit.value) throw new Error('Units apply only to number properties.');
        return {name: f.name.value, type: f.type.value, value: f.value.value, unit: f.unit.value};
      })
    };
    const components = authorDraft.components.slice();
    if (editingComponent === null) components.push(component); else components[editingComponent] = component;
    DSLAuthor.generate({...authorDraft, components});
    authorDraft.components = components;
    clearComponent(); renderDraftList(); dirtyAuthor();
    $('component-dialog')?.close();
    notice('Component saved in the draft. Click Apply draft to generate and check DSL.');
  } catch (error) { notice(error.message, true); }
};

for(const id of ['component-category','component-name'])bindFieldCheck($(id),identifierError);
bindFieldCheck($('picker-name'),identifierError);

$('apply-author').onclick = () => job(async () => {
  if (componentPending) throw new Error('Save or discard the current component form first.');
  authorDraft.modelType = $('author-type').value;
  authorDraft.name = $('author-name').value;
  authorDirty = true; generatedSource = null;
  const candidate = DSLAuthor.generate(authorDraft);
  await load(candidate, 'authored.dsl');
  if (!ast) { window.showView?.('validation'); return; }
  generatedSource = candidate;
  authorDirty = false;
  window.showView?.('validation');
  notice('Generated DSL parses successfully. Select profiles and configuration options, then Validate computer.');
});

$('download-dsl').onclick = () => {
  if (!exportReady()) return;
  const url = URL.createObjectURL(new Blob([source], {type: 'text/plain;charset=utf-8'}));
  const link = el('a'); link.href = url; link.download = 'authored.dsl';
  document.body.append(link); link.click(); link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  notice('DSL download requested. Use Save project as well to resume editing later.');
};

$('save-project').onclick = () => {
  if (busy || !authorMode || componentPending) return;
  try {
    const draft = {...authorDraft, modelType: $('author-type').value, name: $('author-name').value};
    const contents = DSLProject.encode(draft);
    const url = URL.createObjectURL(new Blob([contents], {type: 'application/json;charset=utf-8'}));
    const link = el('a'); link.href = url; link.download = 'computer.hardware-project.json';
    document.body.append(link); link.click(); link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    unsavedDraft = false;
    window.viewControls?.();
    notice('Project download requested. Keep the JSON file and use Open project to continue editing later.');
  } catch (error) { notice(error.message, true); }
};

function openEditableProject(draft, name) {
  if ((unsavedDraft || componentPending) && !window.confirm('Replace the current unsaved draft? Save project first to keep it.')) return false;
  authorDraft = draft;
  authorMode = true; authorDirty = true; unsavedDraft = false; generatedSource = null;
  clearComponent();
  $('author-type').value = draft.modelType; $('author-name').value = draft.name;
  $('author-panel').hidden = false; renderDraftList();
  window.showView?.('builder');
  version++; ast = null; source = ''; documentId = '';
  $('source').value = ''; $('document-name').textContent = name;
  options('computer', []); invalidate(); draw();
  return true;
}

window.loadStarterProject = async data => {
  const draft = DSLProject.decode(JSON.stringify(data.project));
  const candidate = DSLAuthor.generate(draft);
  if (!openEditableProject(draft, data.documentId)) return;
  for (const [id, key] of [['catalog','catalogId'], ['types','typeProfileId'], ['completion','completionProfileId'], ['mode','mode']]) {
    $(id).value = data.settings[key];
    $(id).dispatchEvent(new Event('change'));
  }
  await load(candidate, data.documentId);
  if (!ast) return;
  generatedSource = candidate; authorDirty = false;
  document.querySelectorAll('#options input').forEach(box => {
    box.checked = (data.settings.selections[box.dataset.group] || []).includes(box.value);
  });
  invalidate();
  window.showView?.('builder');
  notice('CompleteDesktop is ready to edit. Standard16 and Complete-mode profiles are selected. Open Validation and click Validate computer.');
};

$('project-file').onchange = event => {
  const file = event.target.files[0];
  event.target.value = '';
  if (!file) return;
  job(async () => {
    if (file.size > DSLProject.MAX_BYTES) throw new Error('Project exceeds the 1 MiB limit.');
    const draft = DSLProject.decode(await file.text());
    // Do not touch the existing document until the whole incoming project is accepted.
    if (!openEditableProject(draft, file.name)) return;
    notice('Editable project opened. Apply draft to parse it, then validate using your chosen catalog and profiles.');
  });
};

window.addEventListener('beforeunload', event => {
  if (unsavedDraft) { event.preventDefault(); event.returnValue = ''; }
});
