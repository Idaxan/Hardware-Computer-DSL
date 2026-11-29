const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const folder=require('node:path').resolve(process.argv[2]);
class Element {
  constructor(tag,text){this.tag=tag;this.text=text;this.children=[];this.dataset={};this.handlers={};this.value='';}
  append(...nodes){this.children.push(...nodes);}
  replaceChildren(...nodes){this.children=nodes;}
  addEventListener(name,fn){this.handlers[name]=fn;}
  setAttribute(k,v){this[k]=v;}
}
const nodes={};
const get=id=>nodes[id]??=(new Element('div'));
get('catalog').value='real-json';get('picker-name').value='MainCPU';
const walk=n=>[n,...n.children.flatMap(walk)];
const scope={window:{},busy:false,authorMode:true,componentPending:false,
  authorDraft:{modelType:'Desktop',name:'DragTest',components:[]},
  $:get,el:(tag,text)=>new Element(tag,text),Option:function(text,value){this.text=text;this.value=value;},
  document:{querySelectorAll:()=>Object.values(nodes).flatMap(walk).filter(n=>['button','input'].includes(n.tag))},
  DSLPicker:require(folder+'/picker.js'),DSLAuthor:require(folder+'/author.js'),
  notice:(text)=>{scope.message=text;},renderDraftList:()=>{},dirtyAuthor:()=>{scope.dirty=(scope.dirty||0)+1;},
  controls:()=>{scope.window.pickerControls?.();scope.window.configControls?.();}};
vm.createContext(scope);
vm.runInContext(fs.readFileSync(folder+'/picker-ui.js','utf8'),scope);
vm.runInContext(fs.readFileSync(folder+'/config-ui.js','utf8'),scope);
function selected(){vm.runInContext("pickerModel={id:'cpu-model',name:'CPU',category:'CPU'};pickerCatalog='real-json';pickerSnapshot='snapshot1';",scope);}
function event(types=[]){return {dataTransfer:{types,setData(type){this.types.push(type);}},preventDefault(){this.prevented=true;},stopPropagation(){}};}
let dragRow;
function start(){
  dragRow=new Element('button','Actual product card');get('picker-results').replaceChildren(dragRow);
  scope.dragRow=dragRow;
  vm.runInContext("bindProductDrag(dragRow, {id:'cpu-model',name:'CPU',category:'CPU'}, pickerCatalog, pickerSnapshot)",scope);
  const e=event();dragRow.handlers.dragstart(e);return e;
}
selected();get('picker-add').onclick();const fromButton=JSON.stringify(scope.authorDraft.components);
scope.authorDraft.components=[];
vm.runInContext('pickerModel=null',scope); // Product row drag needs no prior selection/detail fetch.
let e=start();get('fixed-drop').handlers.dragover(e);assert.equal(e.prevented,true);
get('fixed-drop').handlers.drop(e);assert.equal(JSON.stringify(scope.authorDraft.components),fromButton);
get('fixed-drop').handlers.drop(e);assert.equal(scope.authorDraft.components.length,1);
e=start();get('fixed-drop').handlers.drop(e);assert.equal(scope.authorDraft.components.length,1); // Duplicate name.
// Foreign transfer markers alone never authorize insertion.
scope.authorDraft.components=[];get('fixed-drop').handlers.drop(event(['application/x-hardware-studio-product']));assert.equal(scope.authorDraft.components.length,0);
e=event(['Files']);get('fixed-drop').handlers.drop(e);assert.equal(e.prevented,true);assert.equal(scope.authorDraft.components.length,0);
// Missing/duplicate instance names retain the same guard as the Add button.
get('picker-name').value='';e=start();get('fixed-drop').handlers.drop(e);assert.equal(scope.authorDraft.components.length,0);
get('picker-name').value='MainCPU';
for(const key of ['busy','componentPending']){
  selected();e=start();scope[key]=true;get('fixed-drop').handlers.drop(e);assert.equal(scope.authorDraft.components.length,0);scope[key]=false;
}
selected();e=start();scope.authorMode=false;get('fixed-drop').handlers.drop(e);assert.equal(scope.authorDraft.components.length,0);scope.authorMode=true;
for(const mutate of [()=>get('catalog').value='other',()=>vm.runInContext("pickerSnapshot='changed'",scope),()=>vm.runInContext("catalogDrag=null",scope)]){
  get('catalog').value='real-json';selected();e=start();mutate();get('fixed-drop').handlers.drop(e);assert.equal(scope.authorDraft.components.length,0);
}
get('catalog').value='real-json';selected();e=start();dragRow.handlers.dragend();get('fixed-drop').handlers.drop(e);assert.equal(scope.authorDraft.components.length,0);
// Actual option handler: quantity/defaults match the existing button path.
get('config-add-group').onclick();
const optionBlock=()=>walk(get('config-groups')).find(n=>n.handlers.drop);
let block=optionBlock();e=start();block.handlers.drop(e);
const option=scope.authorDraft.groups[0].options[0];assert.equal(option.components.length,1);
const fromDrop=JSON.stringify(option.components[0]);
const button=walk(get('config-groups')).find(n=>n.text==='Add selected catalog product to option');button.onclick();
assert.equal(JSON.stringify(option.components[1]),fromDrop);
assert.equal(option.components[0].quantity,'1');assert.equal(option.components[0].instancePrefix,'');
block=optionBlock();e=start();scope.authorDraft.groups=[];block.handlers.drop(e);assert.equal(option.components.length,2);
assert.ok(scope.dirty>0);
console.log('Fixed/bundle drop equivalence and foreign/stale/busy/pending/removed-target guards passed (DOM double).');
