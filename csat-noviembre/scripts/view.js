const { chromium } = require('playwright');
(async () => {
  const [out,file,w,h,scheme,hash,scrollY] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport:{width:+w,height:+h}, colorScheme:scheme, deviceScaleFactor:1 });
  await p.goto('file://'+file+(hash||'')); await p.waitForTimeout(1300);
  if (+scrollY) { await p.evaluate(y=>window.scrollTo(0,y), +scrollY); await p.waitForTimeout(400); }
  await p.screenshot({path:out}); await b.close();
})();
