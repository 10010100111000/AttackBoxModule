'use strict';
const http=require('http'),fs=require('fs'),puppeteer=require('puppeteer');
function check(port){return new Promise(resolve=>{const req=http.get({host:'127.0.0.1',port,path:'/healthz',timeout:2500},res=>{let body='';res.setEncoding('utf8');res.on('data',x=>body+=x);res.on('end',()=>{try{const d=JSON.parse(body);resolve(res.statusCode===200&&d.status==='ok'&&d.database==='ok');}catch(_e){resolve(false);}});});req.on('timeout',()=>req.destroy());req.on('error',()=>resolve(false));});}
(async()=>{if(!fs.existsSync(puppeteer.executablePath()))throw Error('Puppeteer browser missing');const ok=await Promise.all([check(3000),check(80)]);if(!ok.every(Boolean))throw Error('Node/OpenResty health failed');})().catch(e=>{console.error(e.message);process.exit(1);});
