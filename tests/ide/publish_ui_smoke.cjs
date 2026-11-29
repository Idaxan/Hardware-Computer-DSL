const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const nodes=Object.fromEntries(['publish-computer','confirm-publish','publish-dialog','publication-status','publication-error','publication-id','publication-version','publication-summary','validate'].map(id=>[id,{value:'',disabled:false,textContent:'',open:false,addEventListener(type,fn){this[type]=fn;},close(){this.open=false;this.closeEvent?.();}}]));
nodes['publish-dialog'].addEventListener=(type,fn)=>nodes['publish-dialog'].closeEvent=fn;
nodes['publication-version'].value='1';
let payload={documentId:'test.dsl',documentVersion:1,source:'Desktop "IdaxanComputer" {}',computer:'IdaxanComputer',catalogId:'real-json',typeProfileId:'real-types',completionProfileId:null,mode:'draft',selections:{MemoryChoise:['standard16']}};
let passed=true,backend='json',posts=[],failure=null;
const scope={structuredClone,JSON,Number,source:payload.source,busy:false,authorMode:true,authorDirty:false,componentPending:false,lastValidatedPublication:null,
  computer:()=>({}),validationPayload:()=>structuredClone(payload),$:id=>nodes[id],notice:()=>{},
  window:{openEditorDialog:id=>{nodes[id].open=true;}},
  api:async(path,body)=>{if(path==='capabilities')return {validationOptions:{catalogs:[{id:'real-json',backend}]}};assert.equal(path,'computer-models/publish');posts.push(body);if(failure)throw Error(failure);return {id:body.modelId,version:body.modelVersion};}
};
scope.job=async fn=>{if(scope.busy)return;scope.busy=true;try{await fn();}catch(e){scope.lastError=e.message;}finally{scope.busy=false;scope.window.publicationControls();}};
nodes.validate.onclick=async()=>{scope.lastValidatedPublication=passed?{payload:structuredClone(payload),result:{completion:{status:'profile_missing'}}}:null;};
vm.createContext(scope);vm.runInContext(fs.readFileSync(process.argv[2],'utf8'),scope);
(async()=>{
  passed=false;await nodes['publish-computer'].onclick();assert.equal(nodes['publish-dialog'].open,false);assert.equal(posts.length,0);
  passed=true;await nodes['publish-computer'].onclick();assert.equal(nodes['publish-dialog'].open,true);assert.equal(posts.length,0);
  assert.ok(nodes['publication-summary'].textContent.includes('MemoryChoise'));
  nodes['publication-id'].value='idaxan-computer';await nodes['confirm-publish'].onclick();assert.equal(posts.length,1);assert.deepEqual(posts[0].selections,{MemoryChoise:['standard16']});assert.equal(nodes['publish-dialog'].open,false);
  await nodes['confirm-publish'].onclick();assert.equal(posts.length,1,'No repeated publication without confirmation');
  await nodes['publish-computer'].onclick();payload.mode='complete';await nodes['confirm-publish'].onclick();assert.equal(posts.length,1,'Stale settings cannot publish');payload.mode='draft';
  await nodes['publish-computer'].onclick();scope.authorDirty=true;await nodes['confirm-publish'].onclick();assert.equal(posts.length,1,'Unapplied draft cannot publish');scope.authorDirty=false;
  scope.window.invalidatePublication();assert.equal(nodes['publish-dialog'].open,false);
  backend='mongo';await nodes['publish-computer'].onclick();assert.equal(nodes['publish-dialog'].open,false);assert.match(scope.lastError,/JSON catalog/);backend='json';
  await nodes['publish-computer'].onclick();nodes['publication-version'].value='0';await nodes['confirm-publish'].onclick();assert.equal(posts.length,1);
  nodes['publication-version'].value='1';failure='MODEL_VERSION_EXISTS';await nodes['confirm-publish'].onclick();assert.match(nodes['publication-error'].textContent,/already exists/);assert.equal(nodes['publish-dialog'].open,true);
  console.log('PASS: validation gate, explicit confirmation, exact names, stale settings/draft, JSON-only publication, version input, duplicate conflict. DOM double only.');
})().catch(e=>{console.error(e);process.exitCode=1;});
