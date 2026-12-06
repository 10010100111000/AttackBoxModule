import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const dir=mkdtempSync(join(tmpdir(),'ttp-orientation-'));
process.env.DATA_DIR=dir;
process.env.SMS_TRANSPORT='lab-inbox';
process.env.TEST_SMS_PHONE='13800000099';

const { db }=await import('../src/db.js');
const { sendOtp,verifyOtp }=await import('../src/sms.js');
const accountId=Number(db.prepare('SELECT id FROM accounts ORDER BY id LIMIT 1').get().id);
const sessionHash='unit-test-session-hash';

test('SMS OTP is single-use and bound to its account and session',async()=>{
  const phone='13800000088';
  await sendOtp(phone,'unit-test',accountId,sessionHash);
  const message=db.prepare('SELECT body FROM sms_messages WHERE phone=? ORDER BY id DESC LIMIT 1').get(phone);
  const match=message.body.match(/(\d{6})/);
  assert.ok(match,'test delivery should contain a six-digit OTP');
  assert.equal(verifyOtp(phone,'unit-test',match[1],accountId+100,sessionHash),null);
  assert.equal(verifyOtp(phone,'unit-test',match[1],accountId,sessionHash)?.phone,phone);
  assert.equal(verifyOtp(phone,'unit-test',match[1],accountId,sessionHash),null);
});

test('wrong OTP attempts are counted and capped',async()=>{
  const phone='13800000087';
  await sendOtp(phone,'unit-test',accountId,sessionHash);
  for(let i=0;i<5;i++)assert.equal(verifyOtp(phone,'unit-test','999999',accountId,sessionHash),null);
  const row=db.prepare('SELECT attempts FROM otp_challenges WHERE phone=? ORDER BY id DESC LIMIT 1').get(phone);
  assert.equal(row.attempts,5);
});

test('resend cooldown is enforced per phone and purpose',async()=>{
  const phone='13800000086';
  await sendOtp(phone,'unit-test',accountId,sessionHash);
  await assert.rejects(()=>sendOtp(phone,'unit-test',accountId,sessionHash),/频繁/);
});

test.after(()=>{db.close();rmSync(dir,{recursive:true,force:true});});
