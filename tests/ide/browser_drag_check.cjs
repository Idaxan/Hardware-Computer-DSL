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
 await evaluate("(async()=>{$('connection').hidden=true;$('workspace').hidden=false;options('catalog',['fixture']);$('author-open').click();$('computer-dialog').close();await $('picker-load').onclick();$('picker-name').value='MainCPU';})()");
 // Scroll only the catalog panel to expose the actual row, not a separate handle.
 await evaluate("$('picker-results').firstElementChild.scrollIntoView({block:'center'})");
 const coords=await evaluate("(()=>{const a=$('picker-results').firstElementChild.getBoundingClientRect(),b=$('fixed-drop').getBoundingClientRect();return {x:a.x+a.width/2,y:a.y+a.height/2,tx:b.x+b.width/2,ty:b.y+b.height/2};})()");
 if(process.env.SCREENSHOT_PATH){const shot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(process.env.SCREENSHOT_PATH,Buffer.from(shot.data,'base64'));}
 await send('Input.dispatchMouseEvent',{type:'mouseMoved',x:coords.x,y:coords.y});
 await send('Input.dispatchMouseEvent',{type:'mousePressed',x:coords.x,y:coords.y,button:'left',clickCount:1});
 for(let i=1;i<=12;i++){await send('Input.dispatchMouseEvent',{type:'mouseMoved',x:coords.x+(coords.tx-coords.x)*i/12,y:coords.y+(coords.ty-coords.y)*i/12,button:'left',buttons:1});await new Promise(r=>setTimeout(r,30));}
 await send('Input.dispatchMouseEvent',{type:'mouseReleased',x:coords.tx,y:coords.ty,button:'left',clickCount:1});
 assert.equal(await evaluate('authorDraft.components.length'),1,'Native product-row drag must add a component');
 assert.equal(await evaluate("authorDraft.components[0].properties[0].value"),'cpu-0');
 await evaluate("for(let i=1;i<30;i++){$('picker-name').value='CPU'+i;$('picker-add').onclick();}");
 for(const width of [1366,1024]){
  await send('Emulation.setDeviceMetricsOverride',{width,height:768,deviceScaleFactor:1,mobile:false});
  const layout=await evaluate("(()=>{const boxes=[...document.querySelectorAll('.author-workspace > *')].map(n=>{const r=n.getBoundingClientRect();return {top:r.top,bottom:r.bottom,left:r.left,right:r.right};});return {boxes,height:innerHeight,width:innerWidth,scroll:document.documentElement.scrollHeight,client:document.documentElement.clientHeight,list:$('author-components').scrollHeight>$('author-components').clientHeight};})()");
  assert.ok(layout.boxes.every(b=>b.top>=0&&b.left>=0&&b.right<=layout.width+1),JSON.stringify(layout));
  assert.ok(layout.list,'Long component list must scroll internally');
  assert.equal(await evaluate("getComputedStyle(document.body).overflowY==='hidden'"),false,'Page must remain scrollable');
 }
 // Real wheel input, not just checking that scrollHeight exceeds clientHeight.
 const point=await evaluate("(()=>{const n=document.querySelector('.catalog-column');n.scrollTop=0;const r=n.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2};})()");
 await send('Input.dispatchMouseEvent',{type:'mouseWheel',x:point.x,y:point.y,deltaX:0,deltaY:400});
 await new Promise(r=>setTimeout(r,200));
 assert.ok(await evaluate("document.querySelector('.catalog-column').scrollTop>0"),'Catalog must respond to mouse wheel');
 await send('Emulation.setDeviceMetricsOverride',{width:1024,height:600,deviceScaleFactor:1,mobile:false});
 await evaluate('window.scrollTo(0,0)');
 const short=await evaluate("({height:document.documentElement.scrollHeight,view:innerHeight,overflow:getComputedStyle(document.body).overflowY})");
 assert.ok(short.height>short.view && short.overflow!=='hidden','Short windows must allow page scrolling');
 await send('Input.dispatchMouseEvent',{type:'mouseWheel',x:10,y:500,deltaX:0,deltaY:400});
 await new Promise(r=>setTimeout(r,200));
 assert.ok(await evaluate('window.scrollY>0'),'Page must respond to mouse wheel outside panels');
 // Native dialogs retain pending edits and Escape closes them.
 await send('Emulation.setDeviceMetricsOverride',{width:1366,height:900,deviceScaleFactor:1,mobile:false});
 await evaluate("window.scrollTo(0,0);$('author-components').firstElementChild.querySelector('button').click()");
 assert.equal(await evaluate("$('component-dialog').open"),true);
 await evaluate("$('component-name').value='UnfinishedName';$('component-name').dispatchEvent(new Event('input',{bubbles:true}))");
 await send('Input.dispatchKeyEvent',{type:'keyDown',key:'Escape',code:'Escape',windowsVirtualKeyCode:27});
 await send('Input.dispatchKeyEvent',{type:'keyUp',key:'Escape',code:'Escape',windowsVirtualKeyCode:27});
 assert.equal(await evaluate("$('component-dialog').open"),false);
 assert.equal(await evaluate('componentPending'),true);
 await evaluate("$('component-open').click()");
 assert.equal(await evaluate("$('component-name').value"),'UnfinishedName');
 await evaluate("$('component-form').requestSubmit()");
 assert.equal(await evaluate("$('component-dialog').open"),false);
 assert.equal(await evaluate('authorDraft.components[0].name'),'UnfinishedName');
 await evaluate("$('author-components').firstElementChild.querySelectorAll('button')[1].click()");
 assert.equal(await evaluate("$('confirm-dialog').open"),true);
 await evaluate("$('confirm-dialog').querySelector('[data-close-dialog]').click()");
 assert.equal(await evaluate('authorDraft.components.length'),30);
 await evaluate("$('author-components').firstElementChild.querySelectorAll('button')[1].click();$('confirm-remove').click()");
 assert.equal(await evaluate('authorDraft.components.length'),29);
 await evaluate("(async()=>{await $('picker-results').firstElementChild.onclick()})()");
 assert.equal(await evaluate("$('product-dialog').open"),true);
 await evaluate("$('product-dialog').close();window.showView('catalog')");
 await new Promise(r=>setTimeout(r,50));
 assert.equal(await evaluate("$('view-catalog').hidden"),false);
 await evaluate("window.showView('builder')");
 await new Promise(r=>setTimeout(r,50));
 assert.equal(await evaluate('authorDraft.components.length'),29);
 if(process.env.SCREENSHOT_PATH){const shot=await send('Page.captureScreenshot',{format:'png'});fs.writeFileSync(process.env.SCREENSHOT_PATH,Buffer.from(shot.data,'base64'));}
 await send('Emulation.setDeviceMetricsOverride',{width:390,height:844,deviceScaleFactor:1,mobile:false});
 assert.ok(await evaluate('document.documentElement.scrollWidth<=innerWidth+1'),'Mobile layout must not overflow horizontally');
 console.log('PASS: native product drag, long-list and page wheel scrolling, sidebar navigation, dialog Escape/retained edits/save, removal confirmation, product drawer and mobile width. Fixture API only.');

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
