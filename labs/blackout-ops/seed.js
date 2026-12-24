'use strict';
const fs=require('fs'),path=require('path'),sqlite3=require('sqlite3').verbose();
const dbPath=process.env.DB_PATH||'/var/lib/blackout-ops/app.sqlite';
fs.mkdirSync(path.dirname(dbPath),{recursive:true});
const admin=JSON.parse(fs.readFileSync('/opt/blackout/seeds/admin.json','utf8'));
const db=new sqlite3.Database(dbPath);
function run(sql,p=[]){return new Promise((resolve,reject)=>db.run(sql,p,function(e){if(e)reject(e);else resolve(this.lastID);}));}
async function seed(){
 await run('PRAGMA journal_mode=WAL');
 await run('CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT,email TEXT NOT NULL UNIQUE,password TEXT NOT NULL,role TEXT NOT NULL,inviteCode TEXT NOT NULL,verified INTEGER NOT NULL DEFAULT 0,createdAt TEXT NOT NULL)');
 await run('CREATE TABLE IF NOT EXISTS incident_reports(id INTEGER PRIMARY KEY AUTOINCREMENT,userId INTEGER NOT NULL,title TEXT NOT NULL,details TEXT NOT NULL,evidenceUrl TEXT,status TEXT NOT NULL DEFAULT "OPEN",createdAt TEXT NOT NULL,FOREIGN KEY(userId) REFERENCES users(id))');
 await run('CREATE TABLE IF NOT EXISTS uploads(id INTEGER PRIMARY KEY AUTOINCREMENT,userId INTEGER NOT NULL,filename TEXT NOT NULL,mimeType TEXT NOT NULL,createdAt TEXT NOT NULL,FOREIGN KEY(userId) REFERENCES users(id))');
 await run('INSERT OR IGNORE INTO users(email,password,role,inviteCode,verified,createdAt) VALUES(?,?,?,?,?,?)',[admin.email,admin.password,'admin','OPS-INITIALIZED',1,new Date().toISOString()]);
}
seed().then(()=>db.close()).catch(e=>{console.error(e);process.exit(1);});
