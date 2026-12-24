'use strict';
const sqlite3 = require('sqlite3').verbose();
const db = new sqlite3.Database(process.env.DB_PATH || '/var/lib/blackout-ops/app.sqlite');
function run(sql, params=[]) { return new Promise((resolve,reject)=>db.run(sql,params,function(e){if(e)reject(e);else resolve({lastID:this.lastID,changes:this.changes});})); }
function get(sql, params=[]) { return new Promise((resolve,reject)=>db.get(sql,params,(e,row)=>e?reject(e):resolve(row||null))); }
function all(sql, params=[]) { return new Promise((resolve,reject)=>db.all(sql,params,(e,rows)=>e?reject(e):resolve(rows||[]))); }
module.exports={db,run,get,all};
