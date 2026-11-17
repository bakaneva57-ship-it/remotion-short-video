// Проверка реального DOM всех слайдов: картинки загрузились, текст в кадре и блоки не перекрываются.
import {spawn} from 'node:child_process';
import {writeFileSync,mkdirSync} from 'node:fs';
import {join,dirname} from 'node:path';
import {tmpdir} from 'node:os';
import {fileURLToPath,pathToFileURL} from 'node:url';
const dir=dirname(fileURLToPath(import.meta.url)),port=9338,sleep=ms=>new Promise(r=>setTimeout(r,ms));
const chrome=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--disable-gpu','--hide-scrollbars',`--remote-debugging-port=${port}`,`--user-data-dir=${join(tmpdir(),'c04-dom-check')}`,'about:blank'],{stdio:'ignore'});
try{
 let page;for(let i=0;i<30&&!page;i++){await sleep(200);page=(await fetch(`http://127.0.0.1:${port}/json/list`).then(r=>r.json(),()=>[])).find(x=>x.type==='page');}
 if(!page)throw Error('Chrome не открылся');const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise(ok=>ws.onopen=ok);let id=0;const pending={};
 ws.onmessage=m=>{const d=JSON.parse(m.data);if(pending[d.id]){d.error?pending[d.id].reject(Error(d.error.message)):pending[d.id].ok(d.result);delete pending[d.id];}};
 const call=(method,params={})=>new Promise((ok,reject)=>{const n=++id;pending[n]={ok,reject};ws.send(JSON.stringify({id:n,method,params}));});
 const evaluate=async expression=>{const r=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
 await call('Emulation.setDeviceMetricsOverride',{width:1080,height:1350,deviceScaleFactor:1,mobile:false});const results=[];
 for(let n=1;n<=7;n++){
  await call('Page.navigate',{url:pathToFileURL(join(dir,'html',String(n).padStart(2,'0')+'.html')).href});
  let ready=false;for(let i=0;i<40&&!ready;i++){await sleep(150);ready=await evaluate("document.readyState==='complete' && [...document.images].every(x=>x.complete)");}
  await evaluate('document.fonts.ready.then(()=>true)');
  const result=await evaluate(`(()=>{const els=[...document.querySelectorAll('.role,.copy,.paper,.evidence')];const boxes=els.map(e=>{const r=e.getBoundingClientRect();return {tag:e.className,text:e.textContent.slice(0,55),x:r.x,y:r.y,right:r.right,bottom:r.bottom}});const outside=boxes.filter(r=>r.x<0||r.y<0||r.right>1080.5||r.bottom>1350.5);const overlaps=[];for(let i=0;i<boxes.length;i++)for(let j=i+1;j<boxes.length;j++){const a=boxes[i],b=boxes[j];if(Math.min(a.right,b.right)-Math.max(a.x,b.x)>2&&Math.min(a.bottom,b.bottom)-Math.max(a.y,b.y)>2)overlaps.push([a.text,b.text]);}return {images:[...document.images].length,missing:[...document.images].filter(x=>!x.naturalWidth).map(x=>x.src),screens:document.querySelectorAll('figure[data-source]').length,outside,overlaps}})()`);
  result.slide=n;results.push(result);if(result.missing.length||result.outside.length||result.overlaps.length||result.screens<1)throw Error(JSON.stringify(result));
 }
 mkdirSync(join(dir,'qa'),{recursive:true});writeFileSync(join(dir,'qa/layout-check-1118.json'),JSON.stringify(results,null,2)+'\n');console.log('7/7: изображения загружены, на каждом есть экран, нет выхода за кадр и перекрытий блоков');ws.close();
}finally{chrome.kill();}
