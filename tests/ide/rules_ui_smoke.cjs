// Real callbacks with a DOM double; not browser rendering/event-bubbling evidence.
const assert=require('node:assert/strict'), fs=require('node:fs'), vm=require('node:vm');
class Element {
  constructor(tag,text) {this.tag=tag;this.text=text;this.children=[];this.dataset={};}
  append(...nodes){this.children.push(...nodes);}
  replaceChildren(){this.children=[];}
  setAttribute(k,v){this[k]=v;}
}
const nodes=Object.fromEntries(['rule-content','rule-add-set','rule-add-block'].map(id=>[id,new Element('button')]));
const walk=n=>[n,...n.children.flatMap(walk)];
const all=()=>[nodes['rule-add-set'],nodes['rule-add-block'],...walk(nodes['rule-content'])];
let dirty=0;
const scope={window:{},busy:false,authorMode:true,componentPending:false,
  authorDraft:{modelType:'Desktop',name:'UI',components:[]},DSLRules:require(process.argv[3]),
  $:id=>nodes[id],el:(t,v)=>new Element(t,v),Option:class extends Element{constructor(t,v){super('option',t);this.value=v;}},
  document:{querySelectorAll:()=>all().filter(n=>['button','textarea','select'].includes(n.tag))},
  controls:()=>scope.window.rulesControls?.(),dirtyAuthor:()=>{dirty++;scope.controls();}};
vm.createContext(scope);vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),scope);
nodes['rule-add-set'].onclick();
const field=label=>all().find(n=>n['aria-label']===label);
field('Left value / reference').value='MainCPU.Socket';field('Left value / reference').oninput();
field('Right value / reference').value='Board.Socket';field('Right value / reference').oninput();
assert.equal(scope.authorDraft.rules.rulesets[0].requirements[0].left.value,'MainCPU.Socket');
assert.equal(field('Left unit (number only)').disabled,true);
nodes['rule-add-block'].onclick();
const button=text=>all().find(n=>n.tag==='button'&&n.text===text);
button('Apply ruleset').onclick();button('Apply ruleset').onclick();
assert.equal(scope.authorDraft.rules.blocks[0].length,2);
assert.equal(scope.authorDraft.rules.blocks[0][0].ruleset,'Rules1');
scope.componentPending=true;scope.controls();const before=JSON.stringify(scope.authorDraft);
assert.equal(nodes['rule-add-set'].disabled,true);
nodes['rule-add-set'].onclick();assert.equal(JSON.stringify(scope.authorDraft),before);
scope.componentPending=false;scope.controls();
field('Left type').value='number';field('Left type').onchange();
assert.equal(field('Left unit (number only)').disabled,false);
field('Left type').value='null';field('Left type').onchange();
assert.equal(field('Left value / reference').disabled,true);
assert.equal(scope.authorDraft.rules.rulesets[0].requirements[0].left.value,'');
assert.ok(dirty>=7);
console.log('Rule UI callbacks and guards passed (DOM double).');
