import { createHash, randomInt, timingSafeEqual } from 'node:crypto';
import { db } from './db.js';

const hash=value=>createHash('sha256').update(value).digest('hex');
const normalize=value=>String(value||'').replace(/[^\d+]/g,'');

async function deliver(phone,body,accountId,sessionHash,purpose){
  if(process.env.SMS_TRANSPORT==='twilio'){
    const sid=process.env.TWILIO_ACCOUNT_SID||'',token=process.env.TWILIO_AUTH_TOKEN||'',from=process.env.TWILIO_FROM||'';
    if(!sid||!token||!from)throw new Error('Twilio SMS configuration is incomplete');
    const form=new URLSearchParams({To:phone,From:from,Body:body});
    const response=await fetch('https://api.twilio.com/2010-04-01/Accounts/'+encodeURIComponent(sid)+'/Messages.json',{
      method:'POST',headers:{Authorization:'Basic '+Buffer.from(sid+':'+token).toString('base64'),'Content-Type':'application/x-www-form-urlencoded'},body:form
    });
    if(!response.ok)throw new Error('SMS provider rejected the message');
    return;
  }
  if(process.env.SMS_TRANSPORT!=='lab-inbox')throw new Error('Unsupported SMS_TRANSPORT');
  db.prepare('INSERT INTO sms_messages(phone,body,created_at,delivered,account_id,session_hash,purpose) VALUES(?,?,?,1,?,?,?)').run(phone,body,Date.now(),accountId,sessionHash,purpose);
}
export async function sendOtp(phone,purpose,accountId,sessionHash){
  phone=normalize(phone);
  if(!/^1\d{10}$/.test(phone))throw new Error('手机号格式不正确。');
  const now=Date.now();
  const last=db.prepare('SELECT created_at FROM otp_challenges WHERE phone=? AND purpose=? ORDER BY id DESC LIMIT 1').get(phone,purpose);
  if(last&&now-Number(last.created_at)<30000)throw new Error('验证码发送过于频繁，请稍后重试。');
  if(purpose==='orientation-phone-change'){
    const accountLast=db.prepare('SELECT created_at FROM otp_challenges WHERE account_id=? AND purpose=? ORDER BY id DESC LIMIT 1').get(accountId,purpose);
    if(accountLast&&now-Number(accountLast.created_at)<30000)throw new Error('该账号的验证码请求过于频繁，请稍后重试。');
  }
  const code=String(randomInt(0,1000000)).padStart(6,'0');
  db.prepare('INSERT INTO otp_challenges(account_id,session_hash,phone,purpose,code_hash,attempts,expires_at,created_at) VALUES(?,?,?,?,?,0,?,?)')
    .run(accountId,sessionHash,phone,purpose,hash(code),now+5*60*1000,now);
  await deliver(phone,'【TTP学院】您的迎新验证码为 '+code+'，5 分钟内有效，请勿向他人透露。',accountId,sessionHash,purpose);
  return {phone,expiresIn:300};
}
export function verifyOtp(phone,purpose,code,accountId,sessionHash){
  phone=normalize(phone);
  const row=db.prepare('SELECT * FROM otp_challenges WHERE account_id=? AND session_hash=? AND phone=? AND purpose=? AND consumed_at IS NULL ORDER BY id DESC LIMIT 1')
    .get(accountId,sessionHash,phone,purpose);
  if(!row||Number(row.expires_at)<Date.now()||Number(row.attempts)>=5)return null;
  const supplied=Buffer.from(hash(String(code||'')),'hex');
  const expected=Buffer.from(row.code_hash,'hex');
  if(supplied.length!==expected.length||!timingSafeEqual(supplied,expected)){
    db.prepare('UPDATE otp_challenges SET attempts=attempts+1 WHERE id=? AND consumed_at IS NULL').run(row.id);
    return null;
  }
  const result=db.prepare('UPDATE otp_challenges SET consumed_at=? WHERE id=? AND account_id=? AND session_hash=? AND phone=? AND purpose=? AND consumed_at IS NULL AND attempts<5 AND expires_at>=?')
    .run(Date.now(),row.id,accountId,sessionHash,phone,purpose,Date.now());
  return Number(result.changes)===1?{id:Number(row.id),phone}:null;
}
export function getTestInboxForSession(sessionHash){
  return db.prepare('SELECT id,phone,body,created_at FROM sms_messages WHERE session_hash=? ORDER BY id DESC LIMIT 30').all(sessionHash);
}
export {normalize};
