'use strict';
// Separate catalog draft, never the computer project or its AST.
let catalogEdit=null, catalogReview=null, catalogDirty=false, catalogPublished=null, catalogProduct=0;
let catalogFields=[];
function catalogChanged(){catalogReview=null;catalogDirty=true;catalogPublished=null;$('catalog-review-output').textContent='Catalog changed. Review before publishing or downloading.';controls();}
function catalogButton(parent,label,action){const b=el('button',label);b.type='button';b.onclick=()=>{if(busy)return;action();renderCatalogEditor();catalogChanged();};parent.append(b);return b;}
function catalogField(parent,label,value,update,check=()=> ''){
  const wrap=el('label',label),multiline=label==='String value'||label==='Category description',f=el(multiline?'textarea':'input');
  f.className='catalog-input';if(multiline)f.rows=2;else f.type='text';
  f.value=value;f.setAttribute('aria-label',label);
  f.oninput=()=>{update(f.value);catalogChanged();};wrap.append(f);parent.append(wrap);
  bindFieldCheck(f,check);catalogFields.push({field:f,check});return f;
}
function catalogNode(kind='string'){return {kind,value:kind==='object'||kind==='array'?[]:kind==='boolean'?'false':kind==='number'?'0':''};}
function nodeEditor(parent,node,depth=0){
  if(depth>16){parent.append(el('p','Nesting limit exceeded. Remove this entry.'));return;}
  const box=el('section',undefined,'catalog-value'),select=el('select');select.setAttribute('aria-label','Value type');
  ['string','number','boolean','null','object','array'].forEach(k=>select.append(new Option(k,k)));select.value=node.kind;
  select.onchange=()=>{if(!window.confirm('Changing the value type clears this value. Continue?')){select.value=node.kind;return;}Object.assign(node,catalogNode(select.value));renderCatalogEditor();catalogChanged();};box.append(select);
  if(node.kind==='object'){
    node.value.forEach((entry,i)=>{const row=el('div',undefined,'catalog-value');catalogField(row,'Property key',entry.key,v=>entry.key=v,v=>node.value.filter(e=>e.key===v).length>1?'Property keys must be unique.':'');nodeEditor(row,entry.node,depth+1);catalogButton(row,'Remove property',()=>node.value.splice(i,1));box.append(row);});
    catalogButton(box,'Add property',()=>node.value.push({key:'',node:catalogNode()}));
    catalogButton(box,'Add quantity property',()=>node.value.push({key:'',node:{kind:'object',value:[{key:'value',node:catalogNode('number')},{key:'unit',node:catalogNode()}]}}));
  }else if(node.kind==='array'){
    node.value.forEach((child,i)=>{const row=el('div',undefined,'catalog-value');nodeEditor(row,child,depth+1);catalogButton(row,'Remove array item',()=>node.value.splice(i,1));box.append(row);});
    catalogButton(box,'Add array item',()=>node.value.push(catalogNode()));
  }else if(node.kind!=='null'){
    catalogField(box,node.kind==='number'?'Exact number':node.kind==='boolean'?'Boolean (true or false)':'String value',node.value,v=>node.value=v,v=>node.kind==='number'&&!/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?$/.test(v)?'Enter a valid JSON number.':node.kind==='boolean'&&!['true','false'].includes(v)?'Enter true or false.':'');
  }
  parent.append(box);
}
function renderCatalogEditor(){
  catalogFields=[];
  $('catalog-categories').replaceChildren();$('catalog-product-fields').replaceChildren();$('catalog-product-select').replaceChildren();
  if(!catalogEdit){controls();return;}
  catalogEdit.document.categories.forEach((category,i)=>{const box=el('section',undefined,'catalog-value');catalogField(box,'Category name',category.name,v=>category.name=v,v=>identifierError(v)||(catalogEdit.document.categories.filter(c=>c.name===v).length>1?'Category names must be unique.':''));catalogField(box,'Category description',category.description,v=>category.description=v);catalogButton(box,'Remove category',()=>catalogEdit.document.categories.splice(i,1));$('catalog-categories').append(box);});
  const models=catalogEdit.document.models;
  catalogProduct=Math.max(0,Math.min(catalogProduct,models.length-1));
  models.forEach((m,i)=>$('catalog-product-select').append(new Option(m.name||'(unnamed product)',String(i))));
  $('catalog-product-select').value=String(catalogProduct);
  const m=models[catalogProduct];if(m){const box=$('catalog-product-fields');
    for(const key of ['id','name','category'])catalogField(box,'Product '+key,m[key],v=>m[key]=v,v=>requiredText(v)||(key==='category'&&!catalogEdit.document.categories.some(c=>c.name===v)?'Choose a category defined in this catalog.':key==='id'&&models.filter(item=>item.id===v).length>1?'Product IDs must be unique.':''));
    catalogField(box,'Manufacturer (blank omits it)',m.manufacturer||'',v=>m.manufacturer=v||null);
    box.append(el('h4','Specifications'));nodeEditor(box,m.specifications);
  }
  controls();
}
window.catalogControls=()=>{
  document.querySelectorAll('#catalog-editor button,#catalog-editor input,#catalog-editor select,#catalog-editor textarea').forEach(n=>n.disabled=busy);
  for(const id of ['catalog-add-category','catalog-add-product','catalog-remove-product','catalog-review'])$(id).disabled=busy||!catalogEdit;
  $('catalog-download').disabled=busy||!catalogReview;
  $('catalog-publish').disabled=busy||!catalogReview;
  $('catalog-mirror').disabled=busy||!catalogPublished||catalogDirty;
  $('catalog-mirror').textContent=catalogPublished?'Copy '+catalogPublished.revision+' to MongoDB':'Copy published revision to MongoDB';
};
async function loadCatalogDraft(){
  const loaded=await api('catalog-editor/'+encodeURIComponent($('catalog').value));
  return loaded;
}
function catalogProfileChoices(){
  options('catalog-editor-profile',[...$('types').options].map(o=>o.value),true);
  $('catalog-editor-profile').options[0].textContent='Schema only (no type/unit check)';
  $('catalog-editor-profile').value=$('types').value;
}
$('catalog-edit-load').onclick=()=>job(async()=>{
  if(catalogDirty&&!window.confirm('Replace unsaved catalog edits? Download reviewed JSON first to keep them.'))return;
  const loaded=await loadCatalogDraft();catalogProfileChoices();catalogEdit=loaded;catalogReview=null;catalogDirty=false;catalogProduct=0;
  catalogPublished=loaded.catalogId.startsWith('managed-json-')?{revision:loaded.catalogId.slice(13),snapshot:loaded.snapshot}:null;
  renderCatalogEditor();$('catalog-review-output').textContent='Editing a copy of '+loaded.catalogId+'. Original data is unchanged.';
});
$('catalog-import-file').onchange=e=>{const file=e.target.files[0];e.target.value='';if(!file)return;job(async()=>{
  if(file.size>262144)throw new Error('Catalog file exceeds 256 KiB.');
  if(catalogDirty&&!window.confirm('Replace unsaved catalog edits with this file?'))return;
  const base=await loadCatalogDraft();const imported=await api('catalog-editor/import',{text:await file.text()});
  catalogProfileChoices();catalogEdit={...base,document:imported.document};catalogProduct=0;renderCatalogEditor();catalogChanged();
});};
$('catalog-product-select').onchange=()=>{catalogProduct=Number($('catalog-product-select').value);renderCatalogEditor();};
$('catalog-editor-profile').onchange=()=>{catalogReview=null;controls();$('catalog-review-output').textContent='Review again with the selected profile.';};
$('catalog-add-category').onclick=()=>{catalogEdit.document.categories.push({name:'',description:''});renderCatalogEditor();catalogChanged();};
$('catalog-add-product').onclick=()=>{catalogEdit.document.models.push({id:'',name:'',category:'',manufacturer:null,specifications:catalogNode('object')});catalogProduct=catalogEdit.document.models.length-1;renderCatalogEditor();catalogChanged();};
$('catalog-remove-product').onclick=()=>{catalogEdit.document.models.splice(catalogProduct,1);renderCatalogEditor();catalogChanged();};
$('catalog-review').onclick=()=>job(async()=>{
  catalogReview=null;
  const invalidProduct=catalogEdit.document.models.findIndex(m=>!m.id.trim()||!m.name.trim()||!m.category.trim()||!catalogEdit.document.categories.some(c=>c.name===m.category)||catalogEdit.document.models.filter(other=>other.id===m.id).length>1);
  if(invalidProduct>=0){catalogProduct=invalidProduct;renderCatalogEditor();}
  const invalid=catalogFields.filter(({field,check})=>!checkField(field,check));
  if(invalid.length){
    $('catalog-review-output').textContent='Correct the highlighted fields before reviewing. Other products and specifications are checked by the server.';
    invalid[0].field.closest('details')?.setAttribute('open','');invalid[0].field.focus();
    throw new Error('Catalog has invalid or missing fields. See the highlighted fields.');
  }
  const payload={catalogId:catalogEdit.catalogId,snapshot:catalogEdit.snapshot,document:catalogEdit.document,typeProfileId:$('catalog-editor-profile').value||null};
  let result;
  try{result=await api('catalog-editor/review',payload);}catch(error){
    $('catalog-review-output').textContent='Review failed: '+error.message;
    if(error.details?.length){
      catalogProduct=Math.max(0,catalogEdit.document.models.findIndex(m=>m.id===error.details[0].modelId));renderCatalogEditor();
      const message=el('p','Product needs attention: '+error.details.filter(d=>d.modelId===catalogEdit.document.models[catalogProduct]?.id).map(d=>d.code).join(', '),'validation-warning');
      message.setAttribute('role','alert');$('catalog-product-fields').prepend(message);
    }
    throw error;
  }
  catalogReview={result,payload};
  $('catalog-review-output').textContent=JSON.stringify({models:result.modelCount,typeChecked:result.typeChecked,changes:result.changes},null,2)+'\n\n'+result.catalogText;
  notice('Review the changes and source accuracy before publishing a new revision.');
});
$('catalog-download').onclick=()=>{
  if(!catalogReview||busy)return;
  const url=URL.createObjectURL(new Blob([catalogReview.result.catalogText],{type:'application/json;charset=utf-8'}));
  const link=el('a');link.href=url;link.download='catalog.json';document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);catalogDirty=false;
  notice('Catalog download requested. Keep the file; Open catalog JSON restores it for editing.');
};
$('catalog-publish').onclick=()=>job(async()=>{
  if(!catalogReview)throw new Error('Review the catalog first.');
  if(!checkField($('catalog-revision'),v=>/^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$/.test(v)?'':'Enter a revision name (1–64 letters, digits, hyphens or underscores; start with a letter or digit).')){$('catalog-revision').focus();throw new Error('Enter a valid revision name.');}
  const result=await api('catalog-editor/publish',{...catalogReview.payload,revision:$('catalog-revision').value,reviewedHash:catalogReview.result.reviewedHash});
  catalogPublished={revision:result.revision,snapshot:result.snapshot};catalogDirty=false;
  const previous=$('catalog').value;const caps=await api('capabilities');options('catalog',caps.validationOptions.catalogs.map(c=>({value:c.id,label:c.id+' · '+c.backend})));$('catalog').value=previous;
  notice('Published '+result.catalogId+'. Select it in Validation setup and reload the picker. Existing catalogs remain unchanged.');
});
$('catalog-mirror').onclick=()=>job(async()=>{
  const result=await api('catalog-editor/mirror',catalogPublished);
  notice('Mongo copy verified: '+result.catalogId+'. Select it in Validation setup.');
});
window.addEventListener('beforeunload',e=>{if(catalogDirty){e.preventDefault();e.returnValue='';}});
