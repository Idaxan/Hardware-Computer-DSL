'use strict';
// Every field writes directly to the separate editor draft. No AST mutation.
function configAction(action) {
  if (busy || !authorMode || componentPending) return;
  action(); renderConfigEditor(); dirtyAuthor();
}
function configField(container, label, value, update) {
  const wrapper = el('label',label), input = el('input');
  input.value = value; input.setAttribute('aria-label',label);
  input.oninput = () => { update(input.value); dirtyAuthor(); };
  wrapper.append(input); container.append(wrapper);
}
function configButton(container, label, action) {
  const button = el('button',label); button.type = 'button';
  button.onclick = () => configAction(action); container.append(button); return button;
}
function emptyBundleEntry() { return {modelRef:'',quantity:'1',instancePrefix:''}; }
function appendSelectedProduct(option) {
  if (!pickerModel || pickerCatalog !== $('catalog').value) return;
  option.components.push({modelRef:pickerModel.id,quantity:'1',instancePrefix:''});
}
function nextConfigName(prefix, values) {
  let n = 1; while (values.some(value => value.name === prefix+n)) n++;
  return prefix+n;
}
function renderConfigEditor() {
  const target = $('config-groups'); target.replaceChildren();
  (authorDraft.groups || []).forEach((group, gi) => {
    const panel = el('section',undefined,'config-group');
    panel.append(el('h3',`Configuration group ${gi+1}`));
    configField(panel,'Group name',group.name,v=>group.name=v);
    configField(panel,'Minimum selected options',group.minSelections,v=>group.minSelections=v);
    configField(panel,'Maximum selected options',group.maxSelections,v=>group.maxSelections=v);
    configButton(panel,'Remove group',()=>authorDraft.groups.splice(gi,1));
    group.options.forEach((option, oi) => {
      const block = el('section',undefined,'config-option');
      block.append(el('p','Drop the selected catalog product here, or use Add selected catalog product below.','drop-hint'));
      window.bindCatalogDrop?.(block, () => {
        if (!(authorDraft.groups || []).some(g => g.options.includes(option))) return;
        configAction(() => appendSelectedProduct(option));
      });
      block.append(el('h4',`Option ${oi+1}`));
      configField(block,'Option name',option.name,v=>option.name=v);
      configButton(block,'Remove option',()=>group.options.splice(oi,1));
      option.components.forEach((entry, ci) => {
        const row = el('div',undefined,'config-entry');
        row.append(el('strong',`Bundle entry ${ci+1}`));
        configField(row,'Catalog ModelRef',entry.modelRef,v=>entry.modelRef=v);
        configField(row,'Quantity',entry.quantity,v=>entry.quantity=v);
        configField(row,'Instance prefix (optional)',entry.instancePrefix,v=>entry.instancePrefix=v);
        configButton(row,'Remove bundle entry',()=>option.components.splice(ci,1));
        block.append(row);
      });
      configButton(block,'Add bundle entry',()=>option.components.push(emptyBundleEntry()));
      const pick = configButton(block,'Add selected catalog product to option',()=>{
        appendSelectedProduct(option);
      });
      pick.dataset.configPicker = 'true';
      configButton(block,'Add option copy',()=>group.options.push({
        name:nextConfigName('Option',group.options),components:option.components.map(c=>({...c}))}));
      panel.append(block);
    });
    configButton(panel,'Add option',()=>group.options.push({name:nextConfigName('Option',group.options),components:[]}));
    target.append(panel);
  });
  controls();
}
window.configControls = () => {
  document.querySelectorAll('#configuration-editor button,#configuration-editor input').forEach(n => {
    n.disabled = busy || !authorMode || componentPending ||
      (n.dataset.configPicker === 'true' && (!pickerModel || pickerCatalog !== $('catalog').value));
  });
};
window.renderConfigEditor = renderConfigEditor;
$('config-add-group').onclick = () => configAction(()=>{
  authorDraft.groups ??= [];
  authorDraft.groups.push({name:nextConfigName('Group',authorDraft.groups),minSelections:'1',maxSelections:'1',
    options:[{name:'Option1',components:[]}]});
});
renderConfigEditor();
