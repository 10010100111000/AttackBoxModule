'use strict';
const puppeteer=require('puppeteer');
const ORIGIN=process.env.BOT_APP_ORIGIN||'http://127.0.0.1:3000';
async function visitReport(url,email,password){
 const target=new URL(url);if(!['http:','https:'].includes(target.protocol))throw Error('Only HTTP(S) evidence URLs are accepted');
 const browser=await puppeteer.launch({headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking','--no-first-run','--no-default-browser-check']});
 try{
  const page=await browser.newPage();page.setDefaultNavigationTimeout(12000);
  await page.goto(ORIGIN+'/',{waitUntil:'domcontentloaded'});
  await page.locator('#email').fill(email);await page.locator('#password').fill(password);await page.locator('#login-submit').click();
  await page.waitForFunction(()=>location.pathname==='/dashboard',{timeout:12000});
  console.log('[blackout-bot] reviewing evidence',target.href);
  await page.goto(target.href,{waitUntil:'load',timeout:12000});await page.waitForTimeout(12000);
 }finally{await browser.close().catch(()=>{});}
}
module.exports={visitReport};
