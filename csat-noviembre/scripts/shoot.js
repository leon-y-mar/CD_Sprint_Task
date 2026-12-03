const { chromium } = require('playwright');
(async () => {
  const out = process.argv[2]; const url = 'file://' + process.argv[3];
  const b = await chromium.launch();
  const shots = [['desk-light',1366,'light',''],['desk-dark',1366,'dark',''],['pane-720',720,'light',''],['phone-390',390,'light',''],['desk-chilis',1366,'light','#chilis'],['phone-raul',390,'dark','#starbucks']];
  for (const [name,w,scheme,hash] of shots) {
    const p = await b.newPage({ viewport:{width:w,height:900}, colorScheme:scheme, deviceScaleFactor:1 });
    const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
    await p.goto(url+hash); await p.waitForTimeout(1500);
    const sw = await p.evaluate(()=>document.documentElement.scrollWidth);
    await p.screenshot({path:`${out}/${name}.png`, fullPage:true});
    console.log(name, 'scrollWidth', sw, 'errors', JSON.stringify(errs));
    await p.close();
  }
  await b.close();
})();
