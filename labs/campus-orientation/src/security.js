import { createHash, randomBytes, timingSafeEqual } from 'node:crypto';
import { db } from './db.js';

const COOKIE='TTPORIENTATION';
const TTL=8*60*60*1000;
const digest=value=>createHash('sha256').update(value).digest('hex');

function readCookie(header,name){
  if(!header)return '';
  for(const part of header.split(';')){
    const p=part.trim(),i=p.indexOf('=');
    if(i>0&&p.slice(0,i)===name)return decodeURIComponent(p.slice(i+1));
  }
  return '';
}
function setCookie(res,token,clear=false){
  const secure=process.env.COOKIE_SECURE==='1'?'; Secure':'';
  res.setHeader('Set-Cookie',COOKIE+'='+(clear?'':encodeURIComponent(token))+'; Path=/; HttpOnly; SameSite=Lax; Max-Age='+(clear?'0':'28800')+secure);
}
function createSession(accountId=null){
  const token=randomBytes(32).toString('base64url');
  const csrf=randomBytes(32).toString('base64url');
  const tokenHash=digest(token);
  db.prepare('INSERT INTO sessions(token_hash,account_id,csrf_token,expires_at,created_at) VALUES(?,?,?,?,?)')
    .run(tokenHash,accountId,csrf,Date.now()+TTL,Date.now());
  return {token,tokenHash,csrf};
}
export function loadSession(req,res,next){
  try{
    const token=readCookie(req.headers.cookie,COOKIE);
    let row=token?db.prepare(
      'SELECT s.token_hash,s.account_id,s.csrf_token,s.mobile_verified,s.verified_account_id,s.verified_phone,s.verified_challenge_id,s.expires_at,a.username,a.display_name,a.role,a.department,a.status,a.must_change_password FROM sessions s LEFT JOIN accounts a ON a.id=s.account_id WHERE s.token_hash=?'
    ).get(digest(token)):null;
    if(row&&(row.expires_at<=Date.now()||row.status==='disabled')){
      db.prepare('DELETE FROM sessions WHERE token_hash=?').run(row.token_hash);row=null;
    }
    if(!row){
      const fresh=createSession();setCookie(res,fresh.token);
      req.session={tokenHash:fresh.tokenHash,csrfToken:fresh.csrf,mobileVerified:0};
      req.user=null;
    }else{
      req.session={tokenHash:row.token_hash,csrfToken:row.csrf_token,mobileVerified:Number(row.mobile_verified),verifiedAccountId:row.verified_account_id,verifiedPhone:row.verified_phone,verifiedChallengeId:row.verified_challenge_id};
      req.user=row.account_id?{id:Number(row.account_id),username:row.username,display_name:row.display_name,role:row.role,department:row.department,status:row.status,must_change_password:Number(row.must_change_password)}:null;
    }
    next();
  }catch(error){next(error);}
}
export function rotateSession(req,res,accountId){
  if(req.session?.tokenHash)db.prepare('DELETE FROM sessions WHERE token_hash=?').run(req.session.tokenHash);
  const fresh=createSession(accountId);setCookie(res,fresh.token);
  req.session={tokenHash:fresh.tokenHash,csrfToken:fresh.csrf,mobileVerified:0};
  return req.session;
}
export function setMobileVerified(req,accountId,phone,challengeId){
  db.prepare('UPDATE sessions SET mobile_verified=1,verified_account_id=?,verified_phone=?,verified_challenge_id=? WHERE token_hash=?')
    .run(accountId,phone,challengeId,req.session.tokenHash);
  req.session.mobileVerified=1;
  req.session.verifiedAccountId=accountId;
  req.session.verifiedPhone=phone;
  req.session.verifiedChallengeId=challengeId;
}
export function clearMobileVerified(req){
  db.prepare('UPDATE sessions SET mobile_verified=0,verified_account_id=NULL,verified_phone=NULL,verified_challenge_id=NULL WHERE token_hash=?')
    .run(req.session.tokenHash);
  req.session.mobileVerified=0;
  req.session.verifiedAccountId=null;
  req.session.verifiedPhone=null;
  req.session.verifiedChallengeId=null;
}
export function destroySession(req,res){
  if(req.session?.tokenHash)db.prepare('DELETE FROM sessions WHERE token_hash=?').run(req.session.tokenHash);
  setCookie(res,'',true);
}
export function requireCsrf(req,res,next){
  const supplied=String(req.body?._csrf||''),expected=String(req.session?.csrfToken||'');
  if(!supplied||!expected)return res.status(403).send('请求校验失败，请刷新页面后重试。');
  const a=Buffer.from(supplied),b=Buffer.from(expected);
  if(a.length!==b.length||!timingSafeEqual(a,b))return res.status(403).send('请求校验失败，请刷新页面后重试。');
  next();
}
export function requireStudent(req,res,next){
  if(!req.user)return res.redirect(303,'/login');
  if(req.user.role!=='student')return res.status(403).send('当前账号不是新生账号。');
  next();
}
export function requireActive(req,res,next){
  if(!req.user)return res.redirect(303,'/login');
  if(req.user.status!=='active'||req.user.must_change_password)return res.redirect(303,'/activate');
  next();
}
export function requireRole(...roles){
  return (req,res,next)=>{
    if(!req.user)return res.redirect(303,'/login');
    if(!roles.includes(req.user.role))return res.status(403).send('当前账号无权访问此功能。');
    next();
  };
}
export {COOKIE};
