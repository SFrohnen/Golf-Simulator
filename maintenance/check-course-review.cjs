/* Run from extracted source after npm install. Pass the local review URL. */
const assert=require('node:assert/strict');
const {chromium}=require(require.resolve('playwright',{paths:[process.cwd()]}));
(async()=>{
 const browser=await chromium.launch({executablePath:process.env.R10_CHROMIUM||undefined});
 try{
  const page=await browser.newPage({viewport:{width:393,height:852}});
  const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.goto(process.argv[2]);
  for(const lie of ['Fairway','Long rough','High grass','Bushes']){
   await page.getByRole('button',{name:lie,exact:true}).click();
   for(let i=0;i<2;i++){
    const text=await page.innerText('#result');
    assert(text.startsWith(lie.toUpperCase()),text);
    assert.equal(text.includes('Lost ball +1'),['Bushes','High grass'].includes(lie));
    await page.locator('#examples button:last-child').click();
   }
  }
  assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
  await page.setViewportSize({width:980,height:795});
  const count=await page.evaluate(async()=>{
   let count=0;
   for(const c of packs)for(const x of c.holes){
    select(c.id,x.number);
    await photo.decode();
    draw();
    if(E.lie(h,h.pin)!=='holed'||!inverse)throw Error(c.id+' '+x.number);
    count++;
   }
   return count;
  });
  assert.equal(count,90);
  assert.deepEqual(errors,[]);
  console.log('PASS 90 layout holes and both B3 landing examples for each lie');
 }finally{await browser.close()}
})();
