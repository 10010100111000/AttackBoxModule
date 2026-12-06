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
const { sendOtp,verifyOtp,getTestInboxForSession }=await import('../src/sms.js');
const accountId=Number(db.prepare('SELECT id FROM accounts ORDER BY id LIMIT 1').get().id);
const sessionHash='unit-test-session-hash';

test('SMS OTP is single-use and bound to its account and session',async()=>{
  const phone='13800000088';
  await sendOtp(phone,'unit-test-single-use',accountId,sessionHash);
  const message=db.prepare('SELECT body FROM sms_messages WHERE phone=? ORDER BY id DESC LIMIT 1').get(phone);
  const match=message.body.match(/(\d{6})/);
  assert.ok(match,'test delivery should contain a six-digit OTP');
  assert.equal(verifyOtp(phone,'unit-test-single-use',match[1],accountId+100,sessionHash),null);
  assert.equal(verifyOtp(phone,'unit-test-single-use',match[1],accountId,sessionHash)?.phone,phone);
  assert.equal(verifyOtp(phone,'unit-test-single-use',match[1],accountId,sessionHash),null);
});

test('test SMS inbox is isolated by browser session',async()=>{
  const secondAccountId=Number(db.prepare('SELECT id FROM accounts WHERE id<>? ORDER BY id LIMIT 1').get(accountId).id);
  const phoneA='13800000085',phoneB='13800000084',phoneC='13800000083';
  await sendOtp(phoneA,'inbox-test-a',accountId,'session-A');
  await sendOtp(phoneB,'inbox-test-b',secondAccountId,'session-A');
  await sendOtp(phoneC,'inbox-test-c',secondAccountId,'session-B');
  const inboxA=getTestInboxForSession('session-A');
  const inboxB=getTestInboxForSession('session-B');
  assert.equal(inboxA.length,2);
  assert.deepEqual(new Set(inboxA.map(message=>message.phone)),new Set([phoneA,phoneB]));
  assert.equal(inboxB.length,1);
  assert.equal(inboxB[0].phone,phoneC);
});

test('wrong OTP attempts are counted and capped',async()=>{
  const phone='13800000087';
  await sendOtp(phone,'unit-test-attempt-cap',accountId,sessionHash);
  for(let i=0;i<5;i++)assert.equal(verifyOtp(phone,'unit-test-attempt-cap','999999',accountId,sessionHash),null);
  const row=db.prepare('SELECT attempts FROM otp_challenges WHERE phone=? ORDER BY id DESC LIMIT 1').get(phone);
  assert.equal(row.attempts,5);
});

test('resend cooldown is enforced per phone and purpose',async()=>{
  const phone='13800000086';
  await sendOtp(phone,'unit-test-phone-cooldown',accountId,sessionHash);
  await assert.rejects(()=>sendOtp(phone,'unit-test-phone-cooldown',accountId,sessionHash),/频繁/);
});


test('OTP resend cooldown is also enforced per account and purpose across phone numbers',async()=>{
  await sendOtp('13800000081','unit-test-account-cooldown',accountId,sessionHash);
  await assert.rejects(()=>sendOtp('13800000082','unit-test-account-cooldown',accountId,sessionHash),/账号.*频繁/);
});

test.after(()=>{db.close();rmSync(dir,{recursive:true,force:true});});
