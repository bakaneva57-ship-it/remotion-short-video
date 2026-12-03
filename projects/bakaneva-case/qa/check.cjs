const {chromium}=require('/private/tmp/bakaneva-browser/node_modules/playwright-core');
const path=require('path');
(async()=>{
 const browser=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
 const page=await browser.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
 const url='file://'+path.resolve(__dirname,'../dist/bakaneva-case.html');
 for(const [name,width,height] of [['desktop',1440,1000],['mobile',390,844],['small',320,740]]){
  await page.setViewportSize({width,height});await page.goto(url);await page.locator('img').evaluateAll(imgs=>imgs.forEach(i=>i.loading='eager'));await page.waitForTimeout(500);
  const result=await page.evaluate(()=>({overflow:document.documentElement.scrollWidth>innerWidth,images:[...document.images].filter(i=>i.getAttribute('src')&&!i.complete||i.getAttribute('src')&&i.naturalWidth===0).length,links:[...document.querySelectorAll('a[href^="#"]')].filter(a=>a.hash&&a.hash!=='#'&&!document.querySelector(a.hash)).length}));
  if(name!=='small')await page.screenshot({path:path.resolve(__dirname,name+'.png'),fullPage:true});
  console.log(name,result);if(result.overflow||result.images||result.links)throw Error('Page verification failed');
 }
 await page.locator('[data-image]').first().click();if(!await page.locator('dialog').evaluate(d=>d.open))throw Error('Lightbox did not open');await page.keyboard.press('Escape');if(await page.locator('dialog').evaluate(d=>d.open))throw Error('Lightbox did not close');
 console.log('Lightbox open/Escape passed; JS errors:',errors);if(errors.length)throw Error('Page errors');await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
