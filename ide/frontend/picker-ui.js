'use strict';
let pickerSnapshot = null, pickerCatalog = null, pickerModel = null;
let pickerNext = null, pickerOffset = 0;
let catalogDrag = null;
function pickerReady() {
  return !busy && authorMode && !componentPending &&
    !!pickerSnapshot && pickerCatalog === $('catalog').value;
}

function resetPicker() {
  catalogDrag = null;
  pickerSnapshot = null; pickerCatalog = null; pickerModel = null; pickerNext = null;
  $('picker-results').replaceChildren(); $('picker-details').textContent = '';
  $('picker-status').textContent = 'Load the catalog to browse products.';
  $('picker-category').replaceChildren(new Option('All categories',''));
  controls();
}
window.pickerControls = () => {
  $('picker-next').disabled = busy || pickerNext === null;
  $('picker-previous').disabled = busy || !pickerSnapshot || pickerOffset === 0;
  $('picker-search').disabled = busy || !pickerSnapshot;
  $('picker-add').disabled = busy || !pickerModel || !authorMode || componentPending;
  for (const row of $('picker-results').children) row.draggable = pickerReady();
};
function pickerPath(suffix) { return `catalogs/${encodeURIComponent(pickerCatalog)}/${suffix}`; }
async function pickerJob(action) {
  await job(async () => {
    try { await action(); }
    catch(error) {
      resetPicker();
      throw new Error(`${error.message}. Reload catalog; check that the selected repository is available. Your draft is unchanged.`);
    }
  });
}
async function pickerPage(offset) {
  catalogDrag = null; pickerModel = null; $('picker-details').textContent = ''; $('picker-results').replaceChildren();
  const params = new URLSearchParams({q:$('picker-query').value,offset:String(offset),limit:'10',snapshot:pickerSnapshot});
  if ($('picker-category').value) params.set('category',$('picker-category').value);
  const page = await api(pickerPath('models')+'?'+params);
  pickerOffset = page.offset; pickerNext = page.nextOffset;
  $('picker-status').textContent = page.total ? `${page.offset+1}–${page.offset+page.models.length} of ${page.total} products` : 'No matching products.';
  for (const model of page.models) {
    const button = el('button',`${model.name} · ${model.category} · ${model.id}`,'outcome');
    bindProductDrag(button, model, pickerCatalog, pickerSnapshot);
    button.onclick = () => pickerJob(async () => {
      catalogDrag = null; pickerModel = null;
      const result = await api(pickerPath('model')+'?'+new URLSearchParams({modelId:model.id,snapshot:pickerSnapshot}));
      pickerModel = result.model;
      $('picker-details').textContent = JSON.stringify(result.model,null,2);
      window.openEditorDialog?.('product-dialog');
      notice('Product selected. Enter a local instance name, then add it to your draft.');
    });
    $('picker-results').append(button);
  }
}
$('picker-load').onclick = () => pickerJob(async () => {
  resetPicker(); pickerCatalog = $('catalog').value;
  const result = await api(pickerPath('categories'));
  pickerSnapshot = result.snapshot;
  for (const category of result.categories) $('picker-category').append(new Option(`${category.name} (${category.modelCount})`,category.name));
  await pickerPage(0);
});
$('picker-search').onclick = () => pickerJob(()=>pickerPage(0));
for (const id of ['picker-query','picker-category']) $(id).addEventListener('input',()=>{
  catalogDrag=null; pickerModel=null; pickerNext=null; pickerOffset=0;
  $('picker-results').replaceChildren(); $('picker-details').textContent='';
  $('picker-status').textContent='Filters changed. Click Search products.'; controls();
});
$('picker-next').onclick = () => pickerJob(()=>pickerPage(pickerNext));
$('picker-previous').onclick = () => pickerJob(()=>pickerPage(Math.max(0,pickerOffset-10)));
$('catalog').addEventListener('change',resetPicker);
$('disconnect').addEventListener('click',resetPicker);
function addPickerComponent() {
  if (busy || !authorMode || componentPending || !pickerModel || pickerCatalog !== $('catalog').value) return;
  try {
    const component = DSLPicker.component(pickerModel,$('picker-name').value,authorDraft.components.map(c=>c.name));
    const components = [...authorDraft.components,component];
    DSLAuthor.generate({...authorDraft,components});
    authorDraft.components = components; renderDraftList(); dirtyAuthor();
    notice('Catalog product added. Apply & review, then validate and save your project.');
  } catch(error) { notice(error.message,true); }
}
$('picker-add').onclick = addPickerComponent;

// The transfer marker is not trusted data: only this page's live drag can insert.
const catalogDragType = 'application/x-hardware-studio-product';
function bindProductDrag(row, model, catalog, snapshot) {
  row.draggable = pickerReady();
  row.addEventListener('dragstart', event => {
    catalogDrag = null;
    if (!pickerReady() || catalog !== pickerCatalog || snapshot !== pickerSnapshot ||
        !Array.from($('picker-results').children).includes(row)) { event.preventDefault(); return; }
    // Search results already contain ID/category: no detail fetch is needed to add ModelRef.
    catalogDrag = {model, catalog, snapshot};
    event.dataTransfer.setData(catalogDragType, 'catalog-product');
    event.dataTransfer.effectAllowed = 'copy';
  });
  row.addEventListener('dragend', () => { catalogDrag = null; });
}
function validCatalogDrag(event) {
  return pickerReady() && catalogDrag &&
    catalogDrag.catalog === pickerCatalog && catalogDrag.snapshot === pickerSnapshot &&
    Array.from(event.dataTransfer?.types || []).includes(catalogDragType);
}
window.bindCatalogDrop = (target, insert) => {
  target.addEventListener('dragover', event => {
    event.preventDefault(); event.stopPropagation();
    event.dataTransfer.dropEffect = validCatalogDrag(event) ? 'copy' : 'none';
  });
  target.addEventListener('drop', event => {
    event.preventDefault(); event.stopPropagation();
    if (!validCatalogDrag(event)) return; // Do not let external file drops navigate away.
    pickerModel = catalogDrag.model;
    $('picker-details').textContent = JSON.stringify(pickerModel,null,2);
    catalogDrag = null; // One insertion per gesture, even if a handler is retriggered.
    insert();
  });
};
window.bindCatalogDrop($('fixed-drop'), addPickerComponent);
