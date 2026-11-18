// Настоящие фрагменты локальной Студии для карусели: только чтение, без отправки форм и изменения оценок.
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const out=join(dirname(fileURLToPath(import.meta.url)),'src/evidence-1118');mkdirSync(out,{recursive:true});
const port=9337, base='http://127.0.0.1:8765', sleep=ms=>new Promise(r=>setTimeout(r,ms));
const chrome=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--disable-gpu','--hide-scrollbars',`--remote-debugging-port=${port}`,`--user-data-dir=${join(tmpdir(),'carousel-04-evidence')}`,'about:blank'],{stdio:'ignore'});
const jobs=[
 ['01-overview','/ready',"document.querySelector('.rd-list')",null,650],
 ['02-topics','/instagram',"document.querySelector('.recipe-card')","document.querySelector('.recipe-card details').open=true",780],
 ['03-montage','/video/video%3Adadaria-reels%2Fochki-danang',"document.querySelector('.rv-player')",null,800],
 ['04-check-details','/video/video%3Adadaria-reels%2Fochki-danang',"document.querySelector('.tl')",null,300],
 ['05-feedback','/video/video%3Adadaria-reels%2Fochki-danang',"document.querySelector('.rv-compose')","document.documentElement.style.zoom='1.5'",500],
 ['06-ready','/ready',"[...document.querySelectorAll('.rd-item')].find(x=>x.textContent.includes('Я не программист'))",null,700],
 ['07-start','/inbox',"document.querySelector('.uploader')",null,400],
];
try {
 let page;
 for(let i=0;i<30&&!page;i++){await sleep(300);page=(await fetch(`http://127.0.0.1:${port}/json/list`).then(x=>x.json(),()=>[])).find(x=>x.type==='page');}
 if(!page)throw Error('Chrome не открылся');
 const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise(ok=>ws.onopen=ok);let id=0;const pending={};
 ws.onmessage=m=>{const d=JSON.parse(m.data);if(pending[d.id]){d.error?pending[d.id].reject(Error(d.error.message)):pending[d.id].ok(d.result);delete pending[d.id];}};
 const call=(method,params={})=>new Promise((ok,reject)=>{const n=++id;pending[n]={ok,reject};ws.send(JSON.stringify({id:n,method,params}));});
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,returnByValue:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
 await call('Emulation.setDeviceMetricsOverride',{width:1360,height:1100,deviceScaleFactor:2,mobile:false});
 const manifest=[];
 for(const [name,path,select,setup,maxHeight] of jobs){
  const viewportWidth=name==='05-feedback'?650:1360;
  await call('Emulation.setDeviceMetricsOverride',{width:viewportWidth,height:1100,deviceScaleFactor:2,mobile:false});
  await call('Page.navigate',{url:base+path});
  let found=false;
  for(let i=0;i<40&&!found;i++){await sleep(400);found=await evaluate(`Boolean(${select})`);}
  if(!found)throw Error('Не найден нужный фрагмент: '+name);
  if(setup)await evaluate(setup);
  await sleep(700);
  await evaluate(`(${select}).scrollIntoView({block:'center'})`);await sleep(300);
  const box=await evaluate(`(()=>{const r=(${select}).getBoundingClientRect();return {x:Math.max(0,r.left+scrollX-12),y:Math.max(0,r.top+scrollY-12),width:Math.min(1320,r.width+24),height:Math.min(${maxHeight},r.height+24),scale:1}})()`);
  const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:true,clip:box});
  writeFileSync(join(out,name+'.png'),Buffer.from(shot.data,'base64'));
  manifest.push({file:name+'.png',url:base+path,selector:select,clip:box,deviceScaleFactor:2,viewportWidth,browserZoom:name==='05-feedback'?1.5:1,captured:new Date().toISOString()});
  console.log(name,Math.round(box.width)+'×'+Math.round(box.height));
 }
 writeFileSync(join(out,'sources.json'),JSON.stringify(manifest,null,2)+'\n');ws.close();
}finally{chrome.kill();}
