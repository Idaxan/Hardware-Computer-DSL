// Execute real UI handlers with a small DOM double; this is not a browser test.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
class Element {
  constructor(tag, text) { this.tag=tag; this.text=text; this.children=[]; this.dataset={}; }
  append(...nodes) { this.children.push(...nodes); }
  replaceChildren() { this.children=[]; }
  setAttribute(key,value) { this[key]=value; }
}
const nodes = Object.fromEntries(['config-groups','config-add-group','catalog'].map(id=>[id,new Element('div')]));
nodes.catalog.value='real-json';
const walk = node => [node,...node.children.flatMap(walk)];
const elements = () => [nodes['config-add-group'],...walk(nodes['config-groups'])];
let dirty=0;
const scope = {window:{},busy:false,authorMode:true,componentPending:false,
  authorDraft:{modelType:'Desktop',name:'UI',components:[]},pickerModel:null,pickerCatalog:null,
  $:id=>nodes[id],el:(tag,text)=>new Element(tag,text),
  document:{querySelectorAll:()=>elements().filter(n=>['button','input'].includes(n.tag)||n===nodes['config-add-group'])},
  dirtyAuthor:()=>{dirty++;scope.controls();},controls:()=>scope.window.configControls?.()};
vm.createContext(scope);
vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),scope);
nodes['config-add-group'].onclick();
assert.equal(scope.authorDraft.groups.length,1);
const button = text => elements().find(n=>n.tag==='button'&&n.text===text);
assert.equal(button('Add selected catalog product to option').disabled,true);
scope.pickerModel={id:'kingston-kvr48u40bs8-16'};scope.pickerCatalog='real-json';scope.controls();
button('Add selected catalog product to option').onclick();
assert.equal(scope.authorDraft.groups[0].options[0].components[0].modelRef,scope.pickerModel.id);
const quantity=elements().find(n=>n['aria-label']==='Quantity');
quantity.value='2';quantity.oninput();
assert.equal(scope.authorDraft.groups[0].options[0].components[0].quantity,'2');
assert.ok(dirty>=3);
scope.componentPending=true;scope.controls();
assert.ok(elements().filter(n=>n.tag==='input'||n.tag==='button').every(n=>n.disabled));
const before=JSON.stringify(scope.authorDraft);
nodes['config-add-group'].onclick();
assert.equal(JSON.stringify(scope.authorDraft),before);
scope.componentPending=false;scope.controls();
button('Add option copy').onclick();
scope.authorDraft.groups[0].options[1].components[0].quantity='3';
assert.equal(scope.authorDraft.groups[0].options[0].components[0].quantity,'2');
scope.pickerCatalog='starter-json';scope.controls();
assert.equal(button('Add selected catalog product to option').disabled,true);
const author=require(process.argv[3]);
assert.ok(author.generate(scope.authorDraft).includes('Config Group1'));
button('Remove group').onclick();
assert.equal(scope.authorDraft.groups.length,0);
console.log('Configuration UI handlers and guards passed (DOM double).');
