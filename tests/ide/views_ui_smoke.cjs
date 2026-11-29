// Real navigation module with a DOM double; not browser rendering verification.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const nodes = {};
for (const page of ['builder', 'catalog', 'validation']) {
  for (const id of ['view-'+page,'nav-'+page,page+'-heading']) nodes[id] = {
    hidden:false, setAttribute(k,v){this[k]=v;}, removeAttribute(k){delete this[k];}, focus(){this.focused=true;}
  };
}
nodes.workspace={hidden:false};nodes['author-name']={value:'My draft'};nodes['edit-status']={};
const listeners={};
const location={hash:'#/unknown'};
const scope={window:{location,history:{replaceState(a,b,hash){location.hash=hash;}},addEventListener(name,fn){listeners[name]=fn;}},
  $:id=>nodes[id],authorMode:true,unsavedDraft:true,componentPending:true,catalogDirty:true};
vm.createContext(scope);vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),scope);
assert.equal(location.hash,'#/builder');
assert.equal(nodes['nav-builder']['aria-current'],'page');
assert.match(nodes['edit-status'].textContent,/Unsaved project changes/);
assert.match(nodes['edit-status'].textContent,/Unsaved catalog changes/);
const retained=nodes['author-name'];
for(const page of ['catalog','validation','builder']) {
  scope.window.showView(page);listeners.hashchange();
  for(const name of ['builder','catalog','validation']) assert.equal(nodes['view-'+name].hidden,name!==page);
  assert.equal(nodes['nav-'+page]['aria-current'],'page');
  assert.equal(nodes[page+'-heading'].focused,true);
  assert.equal(nodes['author-name'],retained);
  assert.equal(retained.value,'My draft');
  assert.equal(scope.componentPending,true);
}
location.hash='#/validation';listeners.hashchange(); // Browser back/forward or deep link.
assert.equal(nodes['view-validation'].hidden,false);
scope.unsavedDraft=false;scope.componentPending=false;scope.catalogDirty=false;scope.window.viewControls();
assert.equal(nodes['edit-status'].textContent,'My draft · Editable project');
scope.window.showView('unknown');assert.equal(location.hash,'#/validation');
console.log('View navigation, retained state, hash history and dirty indicators passed.');
