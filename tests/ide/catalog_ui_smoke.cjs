// Real catalog UI callbacks with a DOM double; no browser rendering claim.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
class Element{
  constructor(tag,text){this.tag=tag;this.text=text;this.children=[];this.dataset={};this.value='';}
  append(...nodes){this.children.push(...nodes);}replaceChildren(){this.children=[];}
  setAttribute(k,v){this[k]=v;}get options(){return this.children;}
}
const ids=['catalog-edit-load','catalog-categories','catalog-product-fields','catalog-product-select','catalog-editor-profile','catalog-add-category','catalog-add-product','catalog-remove-product','catalog-review','catalog-download','catalog-publish','catalog-mirror','catalog-review-output','catalog-revision','catalog-import-file','catalog','types'];
const nodes=Object.fromEntries(ids.map(id=>[id,new Element('button')]));nodes.catalog.value='real-json';nodes.types.value='real-types';nodes.types.append({value:'real-types'});
const walk=n=>[n,...(n.children||[]).flatMap(walk)];const all=()=>Object.values(nodes).flatMap(walk);
const document={categories:[{name:'CPU',description:''}],models:[{id:'cpu',name:'CPU',category:'CPU',manufacturer:null,specifications:{kind:'object',value:[{key:'CoreCount',node:{kind:'number',value:'9007199254740993'}}]}}]};
let reviews=0;
const scope={window:{confirm:()=>true,addEventListener:()=>{}},busy:false,notice:()=>{},
  bindFieldCheck:()=>{},checkField:(field,check)=>!check(field.value),requiredText:v=>v.trim()?'':'Required',identifierError:v=>/^[A-Za-z_][A-Za-z0-9_]*$/.test(v)?'':'Invalid',
  $:id=>nodes[id],el:(t,v)=>new Element(t,v),Option:class extends Element{constructor(t,v){super('option',t);this.value=v;}},
  document:{querySelectorAll:()=>all()},
  options:(id,values,empty)=>{nodes[id].replaceChildren();if(empty)nodes[id].append({value:''});values.forEach(v=>nodes[id].append({value:v}));},
  controls:()=>scope.window.catalogControls?.(),job:async action=>{scope.busy=true;try{await action();}finally{scope.busy=false;scope.controls();}},
  api:async(path,payload)=>{
    if(path==='catalog-editor/real-json')return {document:structuredClone(document),catalogId:'real-json',snapshot:'a'.repeat(64)};
    if(path==='catalog-editor/review'){reviews++;assert.equal(payload.document.models[0].specifications.value[0].node.value,'9007199254740995');return {catalogText:'{}',reviewedHash:'b'.repeat(64),changes:{},modelCount:1,typeChecked:true};}
    throw Error('Unexpected endpoint '+path);
  }};
vm.createContext(scope);vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),scope);
(async()=>{
  await nodes['catalog-edit-load'].onclick();
  assert.equal(nodes['catalog-publish'].disabled,true);
  let number=all().find(n=>n['aria-label']==='Exact number');
  assert.equal(number.value,'9007199254740993');number.value='9007199254740995';number.oninput();
  await nodes['catalog-review'].onclick();assert.equal(reviews,1);assert.equal(nodes['catalog-publish'].disabled,false);
  const name=all().find(n=>n['aria-label']==='Product name');name.value='Edited';name.oninput();
  assert.equal(nodes['catalog-publish'].disabled,true);assert.equal(nodes['catalog-download'].disabled,true);
  const quantity=all().find(n=>n.text==='Add quantity property');quantity.onclick();
  assert.equal(all().filter(n=>n['aria-label']==='Property key').length,4);
  nodes['catalog-add-product'].onclick();assert.equal(nodes['catalog-product-select'].options.length,2);
  nodes['catalog-remove-product'].onclick();assert.equal(nodes['catalog-product-select'].options.length,1);
  scope.busy=true;scope.controls();assert.ok(all().every(n=>n.disabled));
  console.log('Catalog UI exact values, review invalidation and editing passed (DOM double).');
})().catch(e=>{console.error(e);process.exitCode=1;});
