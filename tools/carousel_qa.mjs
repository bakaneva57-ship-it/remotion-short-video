// DOM-проверка всех слайдов карусели перед Критиком: node tools/carousel_qa.mjs projects/.../carousels/NN-name
import {spawn,execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFileSync,readdirSync,mkdirSync,writeFileSync} from 'node:fs';
import {resolve,join,dirname} from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
const dir=resolve(process.argv[2]),port=Number(process.env.CAROUSEL_QA_PORT??9351),sleep=ms=>new Promise(r=>setTimeout(r,ms));
function revision(){const h=createHash('sha256');for(const [sub,ext]of[['html','.html'],['png','.png']])for(const f of readdirSync(join(dir,sub)).filter(f=>f.endsWith(ext)).sort()){h.update(`${sub}/${f}\0`);h.update(readFileSync(join(dir,sub,f)));}return h.digest('hex');}
const before=revision(), root=dirname(dirname(fileURLToPath(import.meta.url)));
mkdirSync(join(dir,'qa/contrast'),{recursive:true});
const chrome=spawn(join(root,'engine/remotion/node_modules/.remotion/chrome-headless-shell/mac-arm64/chrome-headless-shell-mac-arm64/chrome-headless-shell'),['--headless=new','--disable-gpu',`--remote-debugging-port=${port}`,`--user-data-dir=/tmp/carousel-qa-${port}`,'about:blank'],{stdio:'ignore'});
try{
 let page;for(let i=0;i<40&&!page;i++){await sleep(250);page=(await fetch(`http://127.0.0.1:${port}/json/list`).then(r=>r.json(),()=>[])).find(x=>x.type==='page');}
 if(!page)throw Error('Chrome unavailable');const ws=new WebSocket(page.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const pending={};
 ws.onmessage=e=>{const d=JSON.parse(e.data);if(d.id){d.error?pending[d.id].reject(Error(d.error.message)):pending[d.id].resolve(d.result);delete pending[d.id];}};
 const call=(method,params={})=>new Promise((resolve,reject)=>{const n=++id;pending[n]={resolve,reject};ws.send(JSON.stringify({id:n,method,params}));});
 const js=async expression=>{const r=await call('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(JSON.stringify(r.exceptionDetails));return r.result.value;};
 await call('Emulation.setDeviceMetricsOverride',{width:1080,height:1350,deviceScaleFactor:1,mobile:false});const slides=[];
 for(const f of readdirSync(join(dir,'html')).filter(f=>f.endsWith('.html')).sort()){
  await call('Page.navigate',{url:pathToFileURL(join(dir,'html',f)).href});await sleep(250);
  await js('Promise.all([document.fonts.ready,...[...document.images].map(i=>i.decode().catch(()=>null))])');
  const result=await js(`(()=>{const errors=[];const nodes=[...document.querySelectorAll('[data-block],.name,.cap,.hook,.role,.copy,.paper,.evidence,.lab')].filter(e=>!e.parentElement.closest('[data-block],.paper,.hook'));if(!nodes.some(e=>e.textContent.trim()))errors.push('Не найден смысловой текстовый блок');const blocks=nodes.map(e=>{const r=e.getBoundingClientRect();return {x:r.x,y:r.y,right:r.right,bottom:r.bottom,text:e.textContent.slice(0,65),class:e.className};});for(const b of blocks)if(b.x<45||b.right>1035||b.y<160||b.bottom>1280)errors.push('Вне внутренних полей: '+b.text);for(let i=0;i<blocks.length;i++)for(let j=i+1;j<blocks.length;j++){const a=blocks[i],b=blocks[j];if(Math.min(a.right,b.right)-Math.max(a.x,b.x)>2&&Math.min(a.bottom,b.bottom)-Math.max(a.y,b.y)>2)errors.push('Пересечение: '+a.text+' / '+b.text);}for(const i of document.images)if(!i.naturalWidth)errors.push('Не загружено: '+i.src);for(const e of nodes.filter(e=>e.textContent.trim())){const style=getComputedStyle(e);if(parseFloat(style.fontSize)<34&&!e.classList.contains('lab'))errors.push('Мелкий основной текст: '+e.textContent.slice(0,40));if(e.scrollHeight>e.clientHeight+2)errors.push('Переполнение текста: '+e.textContent.slice(0,40));}return {blocks,errors};})()`);
  const ranges=await js(`(()=>{const out=[];const walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let node;while(node=walk.nextNode()){if(!node.textContent.trim()||node.parentElement.closest('style,script,[data-qa-blur]'))continue;const style=getComputedStyle(node.parentElement);if(style.visibility==='hidden'||style.display==='none')continue;const color=(style.color.match(/[0-9.]+/g)||[]).map(Number);if(!color.length)continue;const range=document.createRange();range.selectNodeContents(node);for(const r of range.getClientRects())if(r.width>1&&r.height>1)out.push({text:node.textContent.trim(),x:r.x,y:r.y,right:r.right,bottom:r.bottom,fontSize:parseFloat(style.fontSize),color});}return out;})()`);
  const stem=f.slice(0,-5), prefix=join(dir,'qa/contrast',stem);
  const normal=await call('Page.captureScreenshot',{format:'png'});writeFileSync(prefix+'-text.png',Buffer.from(normal.data,'base64'));
  await js(`(()=>{const s=document.createElement('style');s.id='contrast-hide-text';s.textContent='*{color:transparent!important;text-shadow:none!important;-webkit-text-stroke:0!important}';document.head.appendChild(s)})()`);await sleep(50);
  const background=await call('Page.captureScreenshot',{format:'png'});writeFileSync(prefix+'-background.png',Buffer.from(background.data,'base64'));await js(`document.getElementById('contrast-hide-text').remove()`);
  writeFileSync(prefix+'-ranges.json',JSON.stringify(ranges));
  const contrast=JSON.parse(execFileSync(join(root,'engine/remotion/.venv/bin/python'),[join(root,'tools/carousel_contrast.py'),prefix+'-text.png',prefix+'-background.png',prefix+'-ranges.json'],{encoding:'utf8'}));
  result.contrast=contrast;for(const line of contrast.lines.filter(x=>!x.passed))result.errors.push('Текст сливается с фоном: '+line.text+' (контраст '+line.p10_ratio+')');
  slides.push({slide:Number(f.slice(0,-5)),...result});
 }
 if(revision()!==before)throw Error('Сборка изменилась во время проверки');mkdirSync(join(dir,'qa'),{recursive:true});writeFileSync(join(dir,'qa/layout.json'),JSON.stringify({revision:before,slides},null,2)+'\n');console.log(JSON.stringify(slides.map(s=>({slide:s.slide,errors:s.errors})),null,2));ws.close();if(slides.some(s=>s.errors.length))process.exitCode=1;
}finally{chrome.kill();}
