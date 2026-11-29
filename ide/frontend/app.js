'use strict';
const $ = id => document.getElementById(id);
let token = '', busy = false, version = 0, source = '', documentId = '', ast = null, selectedNode = null;
const el = (tag, text, cls) => {const n=document.createElement(tag); if(text!==undefined)n.textContent=text; if(cls)n.className=cls; return n;};
function notice(text,error=false){$('notice').textContent=text;$('notice').classList.toggle('error',error);}
let fieldErrorSequence=0;
function fieldFeedback(field,message=''){
  if(!field.errorNote){
    field.errorNote=el('small',undefined,'field-error');field.errorNote.id='field-error-'+(++fieldErrorSequence);
    field.after(field.errorNote);field.setAttribute('aria-describedby',field.errorNote.id);
  }
  field.setAttribute('aria-invalid',message?'true':'false');field.errorNote.textContent=message;field.errorNote.hidden=!message;
  return !message;
}
function checkField(field,check){const message=check(field.value);fieldFeedback(field,message);return !message;}
function bindFieldCheck(field,check){field.addEventListener('blur',()=>checkField(field,check));field.addEventListener('invalid',()=>checkField(field,check));field.addEventListener('input',()=>{if(field.getAttribute('aria-invalid')==='true')checkField(field,check);});}
function requiredText(value){return value.trim()?'':'This field is required.';}
function identifierError(value){try{DSLAuthor.identifier(value);return '';}catch{return 'Enter a name using letters, digits or underscores; start with a letter or underscore and avoid reserved words.';}}
function controls(){document.querySelectorAll('#workspace button,#workspace select,#workspace input,#workspace textarea:not([readonly]),#disconnect').forEach(n=>n.disabled=busy);$('validate').disabled=busy||!computer();window.authorControls?.();window.pickerControls?.();window.configControls?.();window.rulesControls?.();window.catalogControls?.();window.viewControls?.();window.publicationControls?.();}
async function job(fn){if(busy)return;busy=true;controls();try{await fn();}catch(e){notice(e.message,true);}finally{busy=false;controls();}}
async function api(path,body){const r=await fetch('/api/v1/'+path,{headers:{'X-DSL-Token':token,...(body?{'Content-Type':'application/json'}:{})},method:body?'POST':'GET',body:body?JSON.stringify(body):undefined});const data=await r.json();if(!r.ok){const error=new Error([...(data.diagnostics||[]).map(d=>d.code),...(Array.isArray(data.details)?data.details:[]).slice(0,10).map(d=>d.modelId+': '+d.code)].join(', ')||`Request failed (${r.status})`);error.details=data.details||[];throw error;}return data;}
function options(id,values,empty=false){const s=$(id);s.replaceChildren();if(empty)s.append(new Option('No profile',''));values.forEach(v=>s.append(new Option(v.label||v,v.value||v)));}
function computer(){return ast?.declarations.find(n=>n.node_type==='ComputerModel'&&n.name.value===$('computer').value);}
function literal(node){if(!node)return '';if(node.node_type==='StringLiteral')return node.value;if(node.node_type==='NumberLiteral')return node.lexeme+(node.unit?' '+node.unit.text:'');if(node.node_type==='BooleanLiteral')return String(node.value);if(node.node_type==='NullLiteral')return 'null';return slice(node.span);}
function slice(span){return Array.from(source).slice(span.start.offset,span.end.offset).join('');}
function utf16(offset){return DSLWorkspace.textareaOffset(source,offset);}
function highlight(span){if(!span)return;$('source-panel').open=true;const box=$('source');box.focus();box.setSelectionRange(utf16(span.start.offset),utf16(span.end.offset));}
function invalidate(){lastValidatedPublication=null;window.invalidatePublication?.();if($('completion').errorNote)fieldFeedback($('completion'));document.querySelectorAll('.validation-affected').forEach(n=>{n.classList.remove('validation-affected');n.querySelectorAll('.issue-label').forEach(label=>label.remove());});notice('Validation needs to run for the current document and selections.');$('result-status').textContent='Not run';$('result-status').className='pill';$('summary').textContent='Validation needs to run for the current document and selections.';$('outcomes').replaceChildren();$('instances').replaceChildren();$('instances-panel').hidden=true;}
function inspect(node,card){selectedNode=node;document.querySelectorAll('.card').forEach(c=>c.classList.remove('selected'));if(card)card.classList.add('selected');$('inspect-title').textContent=node.name?.text||node.name?.value||node.node_type;$('inspect-subtitle').textContent=`${node.node_type} · line ${node.span.start.line}`;$('properties').replaceChildren();const props=node.properties||[];if(props.length){for(const p of props){const row=el('div',undefined,'property');row.append(el('b',p.name.text),el('span',literal(p.value)));$('properties').append(row);}}else $('properties').append(el('pre',slice(node.span)));$('lookup').hidden=!props.some(p=>p.name.text==='ModelRef');$('product').hidden=true;highlight(node.span);}
function card(node,label,subtitle,cls=''){const b=el('button',undefined,'card '+cls);b.sourceNode=node;b.append(el('span',label,'category'),el('strong',node.name?.text||node.name?.value||'Compatibility rules'),el('small',subtitle));b.onclick=()=>inspect(node,b);return b;}
function draw(){const model=computer();$('cards').replaceChildren();$('options').replaceChildren();$('rulesets').replaceChildren();selectedNode=null;$('lookup').hidden=true;$('product').hidden=true;$('properties').replaceChildren();$('inspect-title').textContent='Select a component';$('inspect-subtitle').textContent='Inspect a declaration and its source location.';for(const ruleset of (ast?.declarations||[]).filter(n=>n.node_type==='Ruleset'))$('rulesets').append(card(ruleset,'Reusable ruleset',`${ruleset.requirements.length} requirements`,'constraint'));if(!model){$('system-title').textContent='No computer declaration';$('count').textContent='0 components';return;}$('system-title').textContent=model.name.value;const items=model.items;const count=items.filter(i=>i.node_type==='ComponentDeclaration').length;$('count').textContent=`${count} fixed components`;
for(const item of items){if(item.node_type==='ComponentDeclaration'){const ref=item.properties.find(p=>p.name.text==='ModelRef');$('cards').append(card(item,item.category.text,ref?literal(ref.value):'Inline local definition'));}else if(item.node_type==='ConfigurationGroup'){$('cards').append(card(item,'Configuration',`${item.items.filter(i=>i.node_type==='ConfigurationOption').length} options`,'group'));$('options').append(el('h3',item.name.text,'group-label'));for(const option of item.items.filter(i=>i.node_type==='ConfigurationOption')){const label=el('label',undefined,'option-check'),box=el('input');box.type='checkbox';box.dataset.group=item.name.text;box.value=option.name.text;box.onchange=invalidate;label.append(box,el('span',option.name.text));$('options').append(label);$('cards').append(card(option,'Option · '+item.name.text,option.properties.some(p=>p.name.text==='Components')?'Component bundle':'Optional component','group'));}}else if(item.node_type==='ConstraintsBlock')$('cards').append(card(item,'Constraints',`${item.items.length} declared requirements / applications`,'constraint'));else $('cards').append(card(item,item.node_type,'Source-backed declaration'));}
controls();}
function markHardware(span,label){
  if(!span)return [];
  const names=[];
  document.querySelectorAll('.card').forEach(card=>{
    const node=card.sourceNode,s=node?.span;
    if(!s||s.source_id!==span.source_id||s.start.offset>span.start.offset||s.end.offset<span.end.offset)return;
    card.classList.add('validation-affected');
    if(!card.querySelector('.issue-label'))card.append(el('small',label,'issue-label'));
    if(node.node_type==='ComponentDeclaration'||node.node_type==='ConfigurationOption')names.push(node.name.text);
  });
  return names;
}
function diagnostics(list){for(const d of list){const names=markHardware(d.span,'Needs attention');if(d.code==='CONFIG_COMPLETION_PROFILE_MISSING')fieldFeedback($('completion'),'Select a matching completion profile for Complete mode.');const button=el('button',`${names.length?names.join(', ')+' · ':''}${d.code}: ${d.message||''}${d.span?' · line '+d.span.start.line:''}`,'outcome error');button.onclick=()=>highlight(d.span);$('outcomes').append(button);}}
function requirementResult(outcome){
  const box=el('div',undefined,'outcome '+outcome.status);
  const rule=el('button',`Requirement ${outcome.occurrence}: ${outcome.status}${outcome.message?' · '+outcome.message:''}`,'result-link');
  rule.onclick=()=>highlight(outcome.span);box.append(rule);
  if(outcome.status!=='passed'){
    if(outcome.hardware?.length){
      box.append(el('p','Hardware involved in this rule:','hint'));
      for(const hardware of outcome.hardware){
        markHardware(hardware.span,'Involved in a failed rule');
        const link=el('button',`${hardware.name} · ${hardware.category} · ${hardware.catalogModelId||'inline'}`,'hardware-link');
        link.onclick=()=>highlight(hardware.span);box.append(link);
      }
    }else box.append(el('p','No hardware could be identified for this rule; inspect its source.','hint'));
  }
  $('outcomes').append(box);
}
async function load(text,id){version++;source=text;documentId=id;ast=null;$('source').value=text;$('document-name').textContent=id;invalidate();options('computer',[]);draw();const current=version;notice('Parsing document…');const result=await api('parse',{documentId,documentVersion:current,source});if(!DSLWorkspace.isCurrentReply(result,documentId,current)||version!==current)return;if(result.status!=='parsed'){$('result-status').textContent='Syntax invalid';$('result-status').className='pill failed';diagnostics(result.diagnostics);notice('The document has syntax errors. Select a diagnostic to locate it.',true);return;}ast=result.ast;options('computer',ast.declarations.filter(n=>n.node_type==='ComputerModel').map(n=>n.name.value));draw();notice('Document loaded. Select a component to inspect it, or validate the computer.');}
$('connect-form').onsubmit=e=>{e.preventDefault();job(async()=>{token=$('token').value;try{const caps=await api('capabilities');options('catalog',caps.validationOptions.catalogs.map(c=>({value:c.id,label:c.id+' · '+c.backend})));options('types',caps.validationOptions.typeProfiles);options('completion',caps.validationOptions.completionProfiles,true);$('connection').hidden=true;$('workspace').hidden=false;$('disconnect').hidden=false;$('token').value='';notice('Connected to the local engine. Load the starter or open a .dsl file.');}catch(e){token='';throw e;}});};
$('starter').onclick=()=>job(async()=>{const data=await api('examples/starter');window.leaveAuthor?.();await load(data.source,data.documentId);window.showView?.('validation');});
$('file').onchange=e=>{const file=e.target.files[0];if(!file)return;job(async()=>{if(file.size>131072)throw new Error('Source file exceeds the 128 KiB limit.');const text=await file.text();window.leaveAuthor?.();await load(text,file.name.slice(0,128));window.showView?.('validation');});e.target.value='';};
$('computer').onchange=()=>{invalidate();draw();};
for(const id of ['catalog','types','completion','mode'])$(id).onchange=()=>{invalidate();$('product').hidden=true;};
let lastValidatedPublication=null;
function validationPayload(){const selections=Object.create(null);document.querySelectorAll('#options input:checked').forEach(box=>(selections[box.dataset.group]??=[]).push(box.value));return {documentId,documentVersion:version,source,computer:$('computer').value,catalogId:$('catalog').value,typeProfileId:$('types').value,completionProfileId:$('completion').value||null,mode:$('mode').value,selections};}
$('validate').onclick=()=>job(async()=>{const payload=validationPayload();const current=version;invalidate();notice('Validating computer…');const result=await api('validate',payload);if(!DSLWorkspace.isCurrentReply(result,documentId,current)||current!==version)return;$('result-status').textContent=result.status;$('result-status').className='pill '+(result.status==='passed'?'success':'failed');$('summary').textContent=`Mode: ${result.mode||$('mode').value} · Completion: ${result.completion?.status||'not checked'} · Stage: ${result.stage}. Results cover only supplied profiles and declared rules.`;diagnostics(result.diagnostics||[]);for(const outcome of result.requirements||[])requirementResult(outcome);if(result.constraintsEvaluated&&!result.requirements?.length)$('outcomes').append(el('p','No compatibility rules were declared. Add require rules or apply a ruleset to check hardware combinations.','validation-warning'));if(result.instances){$('instances-panel').hidden=false;for(const instance of result.instances)$('instances').append(el('p',`${instance.name} · ${instance.category} · ${instance.catalogModelId||'inline'}`));}if(result.status==='passed')lastValidatedPublication={payload,result};notice(result.status==='passed'?'Requested checks passed. Review the completion status before interpreting the result.':'Validation found issues. Select a result to inspect its source.',result.status!=='passed');});
$('lookup').onclick=()=>job(async()=>{const ref=selectedNode?.properties?.find(p=>p.name.text==='ModelRef');if(!ref)return;const result=await api(`catalogs/${encodeURIComponent($('catalog').value)}/model?modelId=${encodeURIComponent(literal(ref.value))}`);$('product').textContent=JSON.stringify(result.model,null,2);$('product').hidden=false;});
$('disconnect').onclick=()=>{window.leaveAuthor?.();token='';version++;ast=null;source='';$('source').value='';$('workspace').hidden=true;$('disconnect').hidden=true;$('connection').hidden=false;$('token').value='';notice('Disconnected. Session token cleared from memory.');};
