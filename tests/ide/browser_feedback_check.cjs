// Optional real-browser acceptance check. Uses installed Edge, no npm dependencies.
const {spawn}=require('node:child_process'),http=require('node:http'),fs=require('node:fs'),path=require('node:path'),os=require('node:os'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../../ide/frontend');
const edge=process.env.EDGE_BINARY || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'hardware-dsl-browser-'));
const models=Array.from({length:10},(_,i)=>({id:'cpu-'+i,name:'Example CPU '+i,category:'CPU'}));
const server=http.createServer((req,res)=>{
 const url=new URL(req.url,'http://localhost');
 if(url.pathname.startsWith('/api/')){
  let data;
  if(url.pathname.endsWith('/categories')) data={snapshot:'test-snapshot',categories:[{name:'CPU',modelCount:10}]};
  else if(url.pathname.endsWith('/models')) data={snapshot:'test-snapshot',offset:0,nextOffset:null,total:10,models};
  else if(url.pathname.endsWith('/model'))data={model:models.find(m=>m.id===url.searchParams.get('modelId'))};
  else {res.writeHead(404);res.end();return;}
  res.setHeader('Content-Type','application/json');res.end(JSON.stringify(data));return;
 }
 const name=url.pathname==='/'?'index.html':url.pathname.replace('/ui/','');
 if(!/^[\w.-]+$/.test(name)){res.writeHead(404);res.end();return;}
 try{const data=fs.readFileSync(path.join(root,name));res.setHeader('Content-Type',name.endsWith('.js')?'text/javascript':name.endsWith('.css')?'text/css':'text/html');res.end(data);}catch{res.writeHead(404);res.end();}
});
let browser,ws;
(async()=>{
 await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
 browser=spawn(edge,['--headless=new','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--user-data-dir='+profile,'about:blank'],{windowsHide:true,stdio:['ignore','ignore','pipe']});
 const endpoint=await new Promise((resolve,reject)=>{
  let output='';const timer=setTimeout(()=>reject(Error('Browser startup timeout')),20000);
  browser.stderr.on('data',chunk=>{output+=chunk;const match=output.match(/DevTools listening on (ws:\/\/[^\s]+)/);if(match){clearTimeout(timer);resolve(match[1]);}});
  browser.on('error',reject);
 });
 const port=new URL(endpoint).port;
 const targets=await (await fetch('http://127.0.0.1:'+port+'/json/list')).json();
 ws=new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
 await new Promise(resolve=>ws.addEventListener('open',resolve,{once:true}));
 let seq=0;const pending=new Map();
 ws.addEventListener('message',event=>{const m=JSON.parse(event.data);if(pending.has(m.id)){const {resolve,reject}=pending.get(m.id);pending.delete(m.id);m.error?reject(Error(JSON.stringify(m.error))):resolve(m.result);}});
 const send=(method,params={})=>new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});
 const evaluate=async expression=>{const r=await send('Runtime.evaluate',{expression,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
 await send('Emulation.setDeviceMetricsOverride',{width:1366,height:768,deviceScaleFactor:1,mobile:false});
 await send('Page.navigate',{url:'http://127.0.0.1:'+server.address().port});
 for(let i=0;i<100;i++){if(await evaluate("typeof window.showView==='function'"))break;await new Promise(r=>setTimeout(r,50));}

 await evaluate(`$('connection').hidden=true;$('workspace').hidden=false;options('catalog',['fixture']);window.showView('catalog');catalogEdit={catalogId:'fixture',snapshot:'a'.repeat(64),document:{categories:[{name:'CPU',description:''}],models:[{id:'cpu',name:'Example CPU',category:'CPU',manufacturer:null,specifications:{kind:'object',value:[{key:'Socket',node:{kind:'string',value:'AM5'}}]}}]}};renderCatalogEditor();`);
 assert.ok(await evaluate(`document.querySelector('[aria-label="Product id"]').getBoundingClientRect().height<60`));
 assert.ok(await evaluate(`document.querySelector('[aria-label="String value"]').getBoundingClientRect().height<90`));
 await evaluate(`const name=document.querySelector('[aria-label="Product name"]');name.value='';name.dispatchEvent(new Event('input'));name.dispatchEvent(new Event('blur'));`);
 assert.equal(await evaluate(`document.querySelector('[aria-label="Product name"]').getAttribute('aria-invalid')`),'true');
 assert.equal(await evaluate(`document.querySelector('[aria-label="Product name"]').errorNote.textContent`),'This field is required.');
 await evaluate(`const name=document.querySelector('[aria-label="Product name"]');name.value='Restored';name.dispatchEvent(new Event('input'));`);
 assert.equal(await evaluate(`document.querySelector('[aria-label="Product name"]').getAttribute('aria-invalid')`),'false');
 if(process.env.SCREENSHOT_PATH){const shot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(process.env.SCREENSHOT_PATH,Buffer.from(shot.data,'base64'));}
 await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:false});
 assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'Mobile catalog must fit');
 await evaluate(`window.showView('validation');source='CPU MainCPU {}';const span={source_id:'test.dsl',start:{offset:0,line:1,column:1},end:{offset:14,line:1,column:15}};const node={node_type:'ComponentDeclaration',name:{text:'MainCPU'},category:{text:'CPU'},properties:[],span};$('cards').replaceChildren(card(node,'CPU','cpu'));requirementResult({occurrence:1,status:'failed',message:'Socket mismatch',span,hardware:[{name:'MainCPU',category:'CPU',catalogModelId:'cpu',span}]});`);
 assert.equal(await evaluate(`document.querySelectorAll('.card.validation-affected').length`),1);
 assert.ok(await evaluate(`$('outcomes').textContent.includes('MainCPU · CPU · cpu')`));
 await evaluate(`document.querySelector('.hardware-link').click()`);
 assert.equal(await evaluate(`$('source-panel').open`),true);
 await evaluate('invalidate()');
 assert.equal(await evaluate(`document.querySelectorAll('.validation-affected').length`),0);
 assert.equal(await evaluate(`$('outcomes').children.length`),0);
 console.log('PASS: compact desktop/mobile catalog, required-field feedback and correction, failed-rule hardware labels, source navigation, stale highlight clearing. Fixture data only.');
})().catch(e=>{console.error(e);process.exitCode=1;}).finally(async()=>{
 if(ws && ws.readyState===WebSocket.OPEN){
  ws.send(JSON.stringify({id:999999,method:'Browser.close'}));
  await new Promise(resolve=>setTimeout(resolve,700));
  ws.close();
 }
 if(browser){browser.kill();await new Promise(resolve=>{if(browser.exitCode!==null)resolve();else{browser.once('exit',resolve);setTimeout(resolve,3000);}});}
 server.closeAllConnections();server.close();
 const resolved=path.resolve(profile),parent=path.resolve(os.tmpdir());
 if(path.dirname(resolved)===parent&&path.basename(resolved).startsWith('hardware-dsl-browser-')){
  try{fs.rmSync(resolved,{recursive:true,force:true,maxRetries:3,retryDelay:250});}catch{console.error('Temporary browser profile retained: '+resolved);}
 }
});
