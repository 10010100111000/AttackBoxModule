'use strict';
const crypto=require('crypto'),db=require('../db'),{visitReport}=require('../bot');
function user(row){return row?{id:String(row.id),email:row.email,role:row.role,inviteCode:row.inviteCode,verified:Boolean(row.verified)}:null;}
async function current(context){const id=context.req.session?.user?.id;if(!id)return null;return db.get('SELECT id,email,password,role,inviteCode,verified FROM users WHERE id=?',[id]);}
async function requireUser(context,verified=true){const u=await current(context);if(!u)throw Error('Authentication required');if(verified&&!u.verified)throw Error('Account verification required');return u;}
async function requireAdmin(context){const u=await requireUser(context);if(u.role!=='admin')throw Error('Administrator access required');return u;}
module.exports={
 user:async({email})=>user(await db.get('SELECT id,email,role,inviteCode,verified FROM users WHERE email=?',[String(email).toLowerCase()])),
 me:async(_args,ctx)=>user(await current(ctx)),
 incidentReports:async(_args,ctx)=>{await requireAdmin(ctx);return db.all('SELECT id,title,details,evidenceUrl,status,createdAt FROM incident_reports ORDER BY id DESC');},
 uploads:async(_args,ctx)=>{const u=await requireUser(ctx);return db.all('SELECT filename,mimeType,createdAt FROM uploads WHERE userId=? ORDER BY id DESC',[u.id]);},
 register:async({email,password})=>{const e=String(email).trim().toLowerCase();if(!e.endsWith('@blackout.ttp'))throw Error('Registration requires a @blackout.ttp address');if(String(password).length<8)throw Error('Access code must contain at least 8 characters');const code=crypto.randomBytes(5).toString('hex').toUpperCase();const id=await db.run('INSERT INTO users(email,password,role,inviteCode,verified,createdAt) VALUES(?,?,?,?,?,?)',[e,String(password),'user',code,0,new Date().toISOString()]);return user(await db.get('SELECT id,email,role,inviteCode,verified FROM users WHERE id=?',[id.lastID]));},
 login:async({email,password},ctx)=>{const u=await db.get('SELECT id,email,password,role,inviteCode,verified FROM users WHERE email=?',[String(email).trim().toLowerCase()]);if(!u||u.password!==String(password))throw Error('Invalid email or access code');ctx.req.session.user={id:u.id,email:u.email,role:u.role,verified:Boolean(u.verified)};return user(u);},
 verifyAccount:async({inviteCode},ctx)=>{const u=await requireUser(ctx,false);if(String(inviteCode)!==u.inviteCode)throw Error('Invalid verification code');await db.run('UPDATE users SET verified=1 WHERE id=?',[u.id]);ctx.req.session.user.verified=true;return user(await db.get('SELECT id,email,role,inviteCode,verified FROM users WHERE id=?',[u.id]));},
 submitIncidentReport:async({title,details,evidenceUrl},ctx)=>{const u=await requireUser(ctx);let target=null;if(evidenceUrl){try{target=new URL(String(evidenceUrl));}catch(_e){throw Error('Evidence URL must be absolute HTTP or HTTPS');}if(!['http:','https:'].includes(target.protocol))throw Error('Evidence URL must use HTTP or HTTPS');}
 const id=await db.run('INSERT INTO incident_reports(userId,title,details,evidenceUrl,status,createdAt) VALUES(?,?,?,?,?,?)',[u.id,String(title),String(details),evidenceUrl?String(evidenceUrl):null,'OPEN',new Date().toISOString()]);
 const report=await db.get('SELECT id,title,details,evidenceUrl,status,createdAt FROM incident_reports WHERE id=?',[id.lastID]);
 if(target){const admin=await db.get("SELECT email,password FROM users WHERE role='admin' LIMIT 1");if(admin)setImmediate(()=>visitReport(String(evidenceUrl),admin.email,admin.password).catch(e=>console.error('[blackout-bot]',e.message)));}
 return report;},
 updateIncidentReportStatus:async({id,status},ctx)=>{await requireAdmin(ctx);const s=String(status).toUpperCase();if(!['OPEN','UNDER_REVIEW','CLOSED'].includes(s))throw Error('Invalid incident status');await db.run('UPDATE incident_reports SET status=? WHERE id=?',[s,Number(id)]);return db.get('SELECT id,title,details,evidenceUrl,status,createdAt FROM incident_reports WHERE id=?',[Number(id)]);}
};
