import { DatabaseSync } from 'node:sqlite';
import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { randomBytes, scryptSync, timingSafeEqual } from 'node:crypto';

const dataDirectory=process.env.DATA_DIR||'/var/lib/campus-orientation';
mkdirSync(dataDirectory,{recursive:true});
export const db=new DatabaseSync(join(dataDirectory,'orientation.sqlite'));
db.exec('PRAGMA foreign_keys = ON; PRAGMA journal_mode = WAL; PRAGMA busy_timeout = 5000;');

db.exec([
"CREATE TABLE IF NOT EXISTS accounts (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL UNIQUE, display_name TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('student','admissions','counselor','finance','checkin','admin')), department TEXT NOT NULL DEFAULT '', password_hash TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending_activation' CHECK(status IN ('pending_activation','active','disabled')), must_change_password INTEGER NOT NULL DEFAULT 0 CHECK(must_change_password IN (0,1)), created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);",
"CREATE TABLE IF NOT EXISTS students (account_id INTEGER PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE, admission_type TEXT NOT NULL CHECK(admission_type IN ('本科','研究生')), candidate_no TEXT UNIQUE, student_no TEXT NOT NULL UNIQUE, phone TEXT NOT NULL, email TEXT NOT NULL DEFAULT '', home_address TEXT NOT NULL DEFAULT '', guardian_name TEXT NOT NULL DEFAULT '', guardian_phone TEXT NOT NULL DEFAULT '', cohort TEXT NOT NULL, dorm_building TEXT NOT NULL DEFAULT '', dorm_room TEXT NOT NULL DEFAULT '', arrival_method TEXT NOT NULL DEFAULT '', arrival_at TEXT NOT NULL DEFAULT '', companion_count INTEGER NOT NULL DEFAULT 0, tuition_status TEXT NOT NULL DEFAULT 'unpaid', green_channel_status TEXT NOT NULL DEFAULT 'not_applied', materials_status TEXT NOT NULL DEFAULT 'not_submitted', online_status TEXT NOT NULL DEFAULT 'not_started', onsite_status TEXT NOT NULL DEFAULT 'not_arrived', registration_code TEXT NOT NULL UNIQUE, submitted_at TEXT, reviewed_by INTEGER REFERENCES accounts(id), reviewed_at TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);",
"CREATE TABLE IF NOT EXISTS otp_challenges (id INTEGER PRIMARY KEY AUTOINCREMENT, account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE, session_hash TEXT NOT NULL, phone TEXT NOT NULL, purpose TEXT NOT NULL, code_hash TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, expires_at INTEGER NOT NULL, consumed_at INTEGER, created_at INTEGER NOT NULL);",
"CREATE INDEX IF NOT EXISTS idx_otp_scope ON otp_challenges(account_id,session_hash,phone,purpose,created_at);",
"CREATE INDEX IF NOT EXISTS idx_otp_account_purpose ON otp_challenges(account_id,purpose,id DESC);",
"CREATE INDEX IF NOT EXISTS idx_otp_phone_purpose ON otp_challenges(phone,purpose,id DESC);",
"CREATE TABLE IF NOT EXISTS sms_messages (id INTEGER PRIMARY KEY AUTOINCREMENT, phone TEXT NOT NULL, body TEXT NOT NULL, created_at INTEGER NOT NULL, delivered INTEGER NOT NULL DEFAULT 1);",
"CREATE TABLE IF NOT EXISTS student_messages (id INTEGER PRIMARY KEY AUTOINCREMENT, account_id INTEGER NOT NULL REFERENCES accounts(id) ON DELETE CASCADE, title TEXT NOT NULL, body TEXT NOT NULL, message_type TEXT NOT NULL DEFAULT 'notice', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);",
"CREATE INDEX IF NOT EXISTS idx_student_messages_account ON student_messages(account_id,created_at);",
"CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY, account_id INTEGER REFERENCES accounts(id) ON DELETE CASCADE, csrf_token TEXT NOT NULL, mobile_verified INTEGER NOT NULL DEFAULT 0, verified_account_id INTEGER REFERENCES accounts(id), verified_phone TEXT, verified_challenge_id INTEGER REFERENCES otp_challenges(id), expires_at INTEGER NOT NULL, created_at INTEGER NOT NULL);",
"CREATE INDEX IF NOT EXISTS idx_sessions_expiry ON sessions(expires_at);",
"CREATE TABLE IF NOT EXISTS green_channel_requests (id INTEGER PRIMARY KEY AUTOINCREMENT, account_id INTEGER NOT NULL REFERENCES accounts(id), reason TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', reviewed_by INTEGER REFERENCES accounts(id), reviewed_at TEXT, created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);",
"CREATE TABLE IF NOT EXISTS identity_events (id INTEGER PRIMARY KEY AUTOINCREMENT, account_id INTEGER NOT NULL REFERENCES accounts(id), event_type TEXT NOT NULL, note TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);",
"CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY AUTOINCREMENT, actor_id INTEGER REFERENCES accounts(id), actor_role TEXT NOT NULL, action TEXT NOT NULL, target_account_id INTEGER REFERENCES accounts(id), details TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);"
].join('\n'));

const smsColumns=new Set(db.prepare('PRAGMA table_info(sms_messages)').all().map(column=>column.name));
if(!smsColumns.has('account_id'))db.exec('ALTER TABLE sms_messages ADD COLUMN account_id INTEGER REFERENCES accounts(id)');
if(!smsColumns.has('session_hash'))db.exec('ALTER TABLE sms_messages ADD COLUMN session_hash TEXT');
if(!smsColumns.has('purpose'))db.exec('ALTER TABLE sms_messages ADD COLUMN purpose TEXT');

export function hashPassword(password){
  const salt=randomBytes(16).toString('hex');
  return 'scrypt$'+salt+'$'+scryptSync(password,salt,64).toString('hex');
}
export function verifyPassword(password,encoded){
  if(typeof encoded!=='string')return false;
  const parts=encoded.split('$');
  if(parts.length!==3||parts[0]!=='scrypt')return false;
  try{
    const expected=Buffer.from(parts[2],'hex');
    const actual=scryptSync(password,parts[1],expected.length);
    return expected.length===actual.length&&timingSafeEqual(expected,actual);
  }catch{return false;}
}
function addAccount(username,name,role,department,password,status){
  const result=db.prepare('INSERT INTO accounts(username,display_name,role,department,password_hash,status,must_change_password) VALUES(?,?,?,?,?,?,?)')
    .run(username,name,role,department,hashPassword(password),status,status==='pending_activation'?1:0);
  return Number(result.lastInsertRowid);
}
const DEFAULT_CREDENTIAL_FLAG='TTP{n7q4m2x6r5v3c6ap}';
const PHONE_BINDING_FLAG='TTP{p6x4n2v7c5m3q6ra}';

function seed(){
  const insertStudent=db.prepare('INSERT OR IGNORE INTO students(account_id,admission_type,candidate_no,student_no,phone,cohort,dorm_building,dorm_room,registration_code) VALUES(?,?,?,?,?,?,?,?,?)');
  if(Number(db.prepare('SELECT COUNT(*) AS n FROM accounts').get().n)===0){
    const students=[
      {username:'20261234567890',name:'林知远',type:'本科',candidate:'20261234567890',number:'2026010201',phone:'13800000099',dept:'信息工程学院',building:'明德苑 3 号楼',room:'402',code:'TTP26-UG-0001'},
      {username:'20261234567891',name:'周亦宁',type:'本科',candidate:'20261234567891',number:'2026010202',phone:'13800000001',dept:'人文学院',building:'明德苑 5 号楼',room:'218',code:'TTP26-UG-0002'},
      {username:'2026003001',name:'沈嘉禾',type:'研究生',candidate:null,number:'2026003001',phone:'13800000002',dept:'信息工程学院',building:'研究生公寓 2 号楼',room:'506',code:'TTP26-GR-0001'}
    ];
    for(const s of students){
      const id=addAccount(s.username,s.name,'student',s.dept,s.username.slice(-6),'pending_activation');
      insertStudent.run(id,s.type,s.candidate,s.number,s.phone,'2026 级',s.building,s.room,s.code);
      db.prepare("INSERT INTO identity_events(account_id,event_type,note) VALUES(?,'admission_imported','招生数据导入，等待新生完成账号激活')").run(id);
    }
    const staff=[
      ['admission_zhou','周老师','admissions','招生办公室','AdmissionDemo2026!'],
      ['counselor_chen','陈老师','counselor','信息工程学院','CounselorDemo2026!'],
      ['finance_li','李老师','finance','财务处','FinanceDemo2026!'],
      ['checkin_wang','王老师','checkin','迎新服务中心','CheckinDemo2026!'],
      ['orientation_admin','迎新管理员','admin','信息化办公室','OrientationAdmin2026!']
    ];
    for(const s of staff)addAccount(s[0],s[1],s[2],s[3],s[4],'active');
  }

  // Synthetic legacy import: the migration marked this student active but
  // did not rotate the predictable initial password or require a password change.
  let legacy=db.prepare('SELECT id FROM accounts WHERE username=?').get('20261234567892');
  if(!legacy){
    const id=addAccount('20261234567892','许明澈','student','信息工程学院','567892','active');
    insertStudent.run(id,'本科','20261234567892','2026010203','13800000003','2026 级','明德苑 3 号楼','403','TTP26-UG-0003');
    db.prepare("INSERT INTO identity_events(account_id,event_type,note) VALUES(?,'legacy_import_activated','旧批次迁移时账号被标记为已激活，但未轮换初始密码')").run(id);
    db.prepare('INSERT INTO student_messages(account_id,title,body,message_type) VALUES(?,?,?,?)')
      .run(id,'迎新系统迁移核对通知','你的迎新账号已从旧批次导入。请在报到前核对个人资料。迁移核对标记：'+DEFAULT_CREDENTIAL_FLAG,'system');
  }

  // Synthetic active recovery target. Its initial secret is high entropy and
  // is not disclosed to players; the challenge reaches it through recovery.
  let recoveryTarget=db.prepare('SELECT id FROM accounts WHERE username=?').get('20261234567893');
  if(!recoveryTarget){
    const id=addAccount('20261234567893','唐予安','student','人文学院',randomBytes(32).toString('base64url'),'active');
    insertStudent.run(id,'本科','20261234567893','2026010204','13800000004','2026 级','明德苑 5 号楼','219','TTP26-UG-0004');
    db.prepare("INSERT INTO identity_events(account_id,event_type,note) VALUES(?,'legacy_recovery_target_created','旧系统账号保留原恢复手机号，等待身份核验')").run(id);
    db.prepare('INSERT INTO student_messages(account_id,title,body,message_type) VALUES(?,?,?,?)')
      .run(id,'个人账号安全核验通知','迎新系统检测到你的账号需要完成安全核验。账号恢复核验记录：'+PHONE_BINDING_FLAG,'system');
  }
}
seed();
