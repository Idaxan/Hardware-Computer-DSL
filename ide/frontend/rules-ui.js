'use strict';
function ruleAction(action) {
  if (busy || !authorMode || componentPending) return;
  authorDraft.groups ??= [];
  authorDraft.rules ??= {rulesets:[],blocks:[]};
  action(); renderRulesEditor(); dirtyAuthor();
}
function ruleButton(parent,label,action) {
  const button = el('button',label); button.type='button';
  button.onclick=()=>ruleAction(action); parent.append(button); return button;
}
function ruleText(parent,label,value,update) {
  const wrapper=el('label',label), field=el('textarea'); field.rows=1;
  field.value=value; field.setAttribute('aria-label',label);
  field.oninput=()=>{update(field.value);dirtyAuthor();};
  wrapper.append(field);parent.append(wrapper);return field;
}
function ruleSelect(parent,label,value,choices,update) {
  const wrapper=el('label',label), field=el('select');field.setAttribute('aria-label',label);
  choices.forEach(v=>field.append(new Option(v,v)));field.value=value;
  field.onchange=()=>ruleAction(()=>update(field.value));
  wrapper.append(field);parent.append(wrapper);
}
function emptyRequirement() {
  return {kind:'require',left:{type:'reference',value:'',unit:''},operator:'==',
    right:{type:'reference',value:'',unit:''},message:'Requirement failed'};
}
function ruleOrder(parent,items,index) {
  ruleButton(parent,'Move up',()=>{if(index>0)[items[index-1],items[index]]=[items[index],items[index-1]];});
  ruleButton(parent,'Move down',()=>{if(index+1<items.length)[items[index],items[index+1]]=[items[index+1],items[index]];});
  ruleButton(parent,'Remove entry',()=>items.splice(index,1));
}
function operandEditor(parent,label,operand) {
  const box=el('div',undefined,'rule-operand');
  ruleSelect(box,label+' type',operand.type,['reference','string','number','boolean','null'],v=>{
    operand.type=v; if(v!=='number')operand.unit='';
    if(v==='null')operand.value='';
    if(v==='boolean')operand.value='true';
  });
  const value=ruleText(box,label+' value / reference',operand.value,v=>operand.value=v);
  value.dataset.ruleInactive=String(operand.type==='null');
  const unit=ruleText(box,label+' unit (number only)',operand.unit,v=>operand.unit=v);
  unit.dataset.ruleInactive=String(operand.type!=='number');
  parent.append(box);
}
function requirementEditor(parent,r) {
  operandEditor(parent,'Left',r.left);
  ruleSelect(parent,'Comparison operator',r.operator,DSLRules.operators,v=>r.operator=v);
  operandEditor(parent,'Right',r.right);
  ruleText(parent,'Failure message',r.message,v=>r.message=v);
}
function renderRulesEditor() {
  const target=$('rule-content');target.replaceChildren();
  const data=authorDraft.rules || {rulesets:[],blocks:[]};
  data.rulesets.forEach((r,index)=>{
    const box=el('section',undefined,'rule-section');box.append(el('h3',`Ruleset ${index+1}`));
    ruleText(box,'Ruleset name',r.name,v=>r.name=v);
    ruleButton(box,'Remove ruleset',()=>data.rulesets.splice(index,1));
    r.requirements.forEach((requirement,i)=>{
      const row=el('section',undefined,'rule-entry');row.append(el('h4',`Requirement ${i+1}`));
      requirementEditor(row,requirement);ruleOrder(row,r.requirements,i);box.append(row);
    });
    ruleButton(box,'Add ruleset requirement',()=>r.requirements.push(emptyRequirement()));target.append(box);
  });
  data.blocks.forEach((block,index)=>{
    const box=el('section',undefined,'rule-section');box.append(el('h3',`Constraints block ${index+1}`));
    ruleOrder(box,data.blocks,index);
    block.forEach((item,i)=>{
      const row=el('section',undefined,'rule-entry');row.append(el('h4',`Entry ${i+1}: ${item.kind}`));
      if(item.kind==='require')requirementEditor(row,item);
      else ruleText(row,'Applied ruleset name',item.ruleset,v=>item.ruleset=v);
      ruleOrder(row,block,i);box.append(row);
    });
    ruleButton(box,'Add inline requirement',()=>block.push(emptyRequirement()));
    ruleButton(box,'Apply ruleset',()=>block.push({kind:'apply',ruleset:data.rulesets[0]?.name||''}));
    target.append(box);
  });
  controls();
}
window.rulesControls=()=>{
  document.querySelectorAll('#rules-editor button,#rules-editor select,#rules-editor textarea').forEach(n=>{
    n.disabled=busy||!authorMode||componentPending||n.dataset.ruleInactive==='true';
  });
};
window.renderRulesEditor=renderRulesEditor;
$('rule-add-set').onclick=()=>ruleAction(()=>{
  const sets=authorDraft.rules.rulesets;let n=1;while(sets.some(r=>r.name==='Rules'+n))n++;
  sets.push({name:'Rules'+n,requirements:[emptyRequirement()]});
});
$('rule-add-block').onclick=()=>ruleAction(()=>authorDraft.rules.blocks.push([]));
renderRulesEditor();
