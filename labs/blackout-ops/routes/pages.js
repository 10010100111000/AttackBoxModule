'use strict';
const fs=require('fs'),path=require('path'),express=require('express'),Busboy=require('busboy'),db=require('../db');
const router=express.Router(),PUBLIC='/opt/blackout/public',UPLOAD=process.env.UPLOAD_DIR||'/var/lib/blackout-ops/uploads',FLAG=process.env.FLAG_PATH||'/opt/blackout/flags/web.txt';
function auth(req,res,next){if(!req.session?.user)return res.redirect('/');next();}
function verified(req,res,next){if(!req.session.user.verified)return res.redirect('/verify');next();}
function admin(req,res,next){if(req.session?.user?.role!=='admin')return res.redirect(req.session?.user?'/dashboard':'/');next();}
router.get('/',(req,res)=>req.session?.user?res.redirect('/dashboard'):res.sendFile(path.join(PUBLIC,'login.html')));
router.get('/register',(_req,res)=>res.sendFile(path.join(PUBLIC,'register.html')));
router.get('/dashboard',auth,verified,(_req,res)=>res.sendFile(path.join(PUBLIC,'dashboard.html')));
router.get('/verify',auth,(_req,res)=>res.sendFile(path.join(PUBLIC,'verify.html')));
router.get('/evidence',auth,verified,(_req,res)=>res.sendFile(path.join(PUBLIC,'evidence.html')));
router.get('/admin',admin,(_req,res)=>res.render('admin',{flag:fs.readFileSync(FLAG,'utf8').trim()}));
router.post('/logout',(req,res)=>req.session.destroy(()=>{res.clearCookie('connect.sid',{path:'/'});res.redirect('/');}));
router.post('/upload',auth,verified,(req,res)=>{
 const parser=Busboy({headers:req.headers,limits:{files:1,fileSize:8*1024*1024}}),writes=[];let info=null,failed=false;
 parser.on('file',(field,file,meta)=>{if(field!=='file'||info){file.resume();return;}const filename=path.basename(meta.filename||'');if(!filename||filename==='.'||filename==='..'){failed=true;file.resume();return;}info={filename,mimeType:meta.mimeType||'application/octet-stream'};const output=fs.createWriteStream(path.join(UPLOAD,filename));writes.push(new Promise((resolve,reject)=>{output.on('finish',resolve);output.on('error',reject);file.on('error',reject);file.on('limit',()=>reject(Error('File too large')));}));file.pipe(output);});
 parser.on('filesLimit',()=>{failed=true;});
 parser.on('error',()=>{if(!res.headersSent)res.status(400).json({error:'Malformed multipart request'});});
 parser.on('close',async()=>{try{if(failed||!info)return res.status(400).json({error:'One evidence file is required'});await Promise.all(writes);await db.run('INSERT INTO uploads(userId,filename,mimeType,createdAt) VALUES(?,?,?,?)',[req.session.user.id,info.filename,info.mimeType,new Date().toISOString()]);res.json({ok:true,...info});}catch(e){console.error('[blackout-upload]',e.message);if(!res.headersSent)res.status(500).json({error:'Upload could not be saved'});}});
 req.pipe(parser);
});
router.use('/files',express.static(UPLOAD,{fallthrough:true,index:false,dotfiles:'deny'}));
module.exports=router;
