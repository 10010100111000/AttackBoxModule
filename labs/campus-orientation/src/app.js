import express from 'express';
import { db, hashPassword, verifyPassword } from './db.js';
import { loadSession, rotateSession, destroySession, setMobileVerified, clearMobileVerified, requireCsrf, requireStudent, requireActive, requireRole } from './security.js';
import { sendOtp, verifyOtp, getTestInboxForSession } from './sms.js';

const app=express();
app.disable('x-powered-by');
app.use(express.urlencoded({extended:false,limit:'32kb'}));
app.use(loadSession);
app.use((req,res,next)=>{
  res.setHeader('X-Content-Type-Options','nosniff');
  res.setHeader('Referrer-Policy','same-origin');
  res.setHeader('Cache-Control','no-store');
  res.setHeader('Content-Security-Policy',"default-src 'self'; style-src 'self'; img-src 'self' data:; form-action 'self'; frame-ancestors 'none'; base-uri 'self'");
  next();
});
app.use('/assets',express.static(new URL('../public/assets/',import.meta.url).pathname,{maxAge:'1h'}));

const roleNames={student:'新生',admissions:'招生办',counselor:'学院辅导员',finance:'财务处',checkin:'现场报到',admin:'系统管理员'};
const statusNames={pending_activation:'待激活',active:'正常',disabled:'已停用',unpaid:'待缴费',paid:'已缴费',not_applied:'未申请',pending:'待审核',approved:'已通过',rejected:'未通过',not_submitted:'未提交',reviewed:'已审核',not_started:'未开始',reviewing:'审核中',online_complete:'网上预报到完成',not_arrived:'尚未到校',arrived:'已到校',registered:'注册完成'};
const h=value=>String(value??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function page(req,res,title,content,status=200){res.status(status).send(layout(req,title,content));}
function layout(req,title,content){
  const u=req.user;
  let nav=[];
  if(!u)nav=[['/','迎新首页'],['/guide','报到指南'],['/admission-roster','新生名单公示'],['/faq','常见问题'],['/login','新生登录']];
  else if(u.role==='student'&&u.status!=='active')nav=[['/activate','账号激活'],['/lab/sms-inbox','实验短信']];
  else if(u.role==='student')nav=[['/portal','我的迎新'],['/portal/messages','通知消息'],['/portal/profile','资料确认'],['/portal/phone-change','手机号变更'],['/portal/arrival','抵校登记'],['/portal/green-channel','绿色通道'],['/lab/sms-inbox','实验短信']];
  else nav=[['/staff','工作台']]
    .concat(['admissions','counselor','admin'].includes(u.role)?[['/staff/students','新生名单']]:[])
    .concat(['counselor','admin'].includes(u.role)?[['/staff/review','资料审核']]:[])
    .concat(['finance','admin'].includes(u.role)?[['/staff/finance','财务审核']]:[])
    .concat(['checkin','admin'].includes(u.role)?[['/staff/checkin','现场核验']]:[])
    .concat(u.role==='admin'?[['/staff/audit','操作审计']]:[]);
  const links=nav.map(n=>'<a href="'+n[0]+'" class="'+(req.path===n[0]?'active':'')+'">'+n[1]+'</a>').join('');
  const account=u?'<span>'+h(u.display_name)+' · '+h(roleNames[u.role])+'</span><form method="post" action="/logout" class="inline"><input type="hidden" name="_csrf" value="'+h(req.session.csrfToken)+'"><button class="link">退出</button></form>':'<a href="/login">登录</a>';
  return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+h(title)+' · TTP 学院</title><link rel="stylesheet" href="/assets/app.css"></head><body><header class="top"><a class="brand" href="/">TTP <span>学院</span></a><span class="term">2026 级新生迎新服务</span><div class="account">'+account+'</div></header><div class="shell"><aside><div class="side-title">迎新服务</div>'+links+'<div class="side-note">TTP 学院<br>数字校园服务中心</div></aside><main><div class="breadcrumb">首页　/　'+h(title)+'</div>'+content+'</main></div><footer>© 2026 TTP 学院 · 新生服务中心　　服务时间：工作日 08:30–17:30</footer></body></html>';
}
function field(label,name,value='',type='text',required=true){
  return '<label>'+label+'<input name="'+name+'" type="'+type+'" value="'+h(value)+'" '+(required?'required':'')+'></label>';
}
function select(label,name,options,value=''){
  return '<label>'+label+'<select name="'+name+'" required>'+options.map(o=>'<option value="'+h(o[0])+'" '+(o[0]===value?'selected':'')+'>'+h(o[1])+'</option>').join('')+'</select></label>';
}
function form(req,action,body,button='保存提交'){
  return '<form method="post" action="'+action+'" class="form"><input type="hidden" name="_csrf" value="'+h(req.session.csrfToken)+'">'+body+'<button class="primary">'+button+'</button></form>';
}
function alert(message,type='info'){return '<div class="alert '+type+'">'+message+'</div>';}
function table(headers,rows){
  return '<div class="table-wrap"><table><thead><tr>'+headers.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
}
function audit(req,action,targetId=null,details=''){
  db.prepare('INSERT INTO audit_logs(actor_id,actor_role,action,target_account_id,details) VALUES(?,?,?,?,?)')
    .run(req.user?.id??null,req.user?.role??'anonymous',action,targetId,details);
}
function getStudent(id){
  return db.prepare('SELECT a.id,a.username,a.display_name,a.role,a.department,a.status,a.must_change_password,s.* FROM accounts a JOIN students s ON s.account_id=a.id WHERE a.id=?').get(id);
}
function getStudentByNumber(value){
  const row=db.prepare('SELECT a.id FROM accounts a JOIN students s ON s.account_id=a.id WHERE s.student_no=? OR s.candidate_no=?').get(value,value);
  return row?getStudent(row.id):null;
}
function allowedStudents(req){
  let rows=db.prepare('SELECT a.id,a.display_name,a.username,a.department,a.status,s.student_no,s.registration_code,s.online_status,s.onsite_status,s.tuition_status FROM accounts a JOIN students s ON s.account_id=a.id ORDER BY a.id').all();
  if(req.user.role==='counselor')rows=rows.filter(x=>x.department===req.user.department);
  return rows;
}

app.get('/health',(req,res)=>res.json({status:'ok',service:'campus-orientation'}));
app.get('/',(req,res)=>page(req,res,'迎新首页',
  '<section class="hero"><div class="eyebrow">TTP ACADEMY · WELCOME 2026</div><h1>欢迎来到 TTP 学院</h1><p>从这里开启你的校园生活。请按指引完成网上预报到，提前了解校园、住宿与入学安排。</p><div class="hero-actions"><a class="primary button" href="/login">进入网上报到</a><a class="secondary button" href="/guide">查看报到指南</a></div><div class="hero-meta"><span>2026 级新生</span><span>网上预报到已开放</span><span>报到地点：主校区</span></div></section>'+
  '<div class="section-head"><div><div class="eyebrow">START HERE</div><h2>新生报到服务</h2></div><span class="muted">按流程逐项完成即可</span></div>'+
  '<div class="cards"><a class="card" href="/guide"><span class="card-icon">01</span><h3>入学须知</h3><p>了解报到时间、材料清单和办理步骤。</p></a><a class="card" href="/login"><span class="card-icon">02</span><h3>网上预报到</h3><p>确认录取资料、联系方式与抵校行程。</p></a><a class="card" href="/faq"><span class="card-icon">03</span><h3>新生常见问题</h3><p>查询缴费、住宿、绿色通道等事项。</p></a></div>'+
  '<section class="notice"><div><div class="eyebrow">IMPORTANT NOTICE</div><h2>2026 级新生报到安排</h2><p>请在抵校前完成网上信息确认。需要办理绿色通道的同学，请提前提交申请并留意审核结果。</p></div><a href="/guide">查看完整安排 →</a></section>'));
app.get('/admission-roster',(req,res)=>{
  const rows=db.prepare('SELECT a.display_name,a.department,s.admission_type,s.candidate_no,s.student_no FROM accounts a JOIN students s ON s.account_id=a.id ORDER BY s.student_no').all();
  page(req,res,'新生名单公示','<h1>2026 级新生报到账号公示</h1><p class="lead">以下为 TTP 学院迎新系统使用的虚构演示名单。请根据录取类型确认登录账号。</p>'+
    table(['姓名','录取类型','迎新登录账号','学院'],rows.map(s=>[h(s.display_name),h(s.admission_type),'<code class="login-id">'+h(s.candidate_no||s.student_no)+'</code>',h(s.department)]))+
    '<div class="notice"><b>账号说明</b><p>本科新生使用考生号，研究生使用学号。初始密码规则请查看《新生入学报到指南》。名单仅用于 TTP 隔离靶场演示。</p></div>');
});
app.get('/guide',(req,res)=>page(req,res,'报到指南',
  '<h1>新生入学报到指南</h1><p class="lead">请按以下步骤完成入学手续。网上预报到与现场核验是两个独立环节。</p><p><a href="/admission-roster">查看 2026 级新生登录账号公示 →</a></p>'+
  '<div class="steps"><article><b>01</b><div><h3>登录迎新账号</h3><p>本科新生使用考生号，研究生使用学号。初始密码为录取账号后六位，首次登录需完成手机验证并设置个人密码。</p></div></article><article><b>02</b><div><h3>确认个人资料</h3><p>核对录取信息，补充联系方式、家庭联系人及抵校安排。</p></div></article><article><b>03</b><div><h3>查看缴费与住宿</h3><p>查询学费状态、宿舍分配；符合条件的同学可申请绿色通道。</p></div></article><article><b>04</b><div><h3>完成网上预报到</h3><p>提交资料后等待学院审核，审核通过后生成报到凭证。</p></div></article><article><b>05</b><div><h3>现场报到核验</h3><p>抵校后出示报到编号，由现场工作人员核验并完成注册。</p></div></article></div>'+
  '<div class="notice"><h3>办理时间</h3><p>网上预报到：2026 年 8 月 20 日至 9 月 5 日<br>现场报到：2026 年 9 月 6 日 08:00–18:00<br>地点：主校区迎新服务大厅</p></div>'));
app.get('/faq',(req,res)=>page(req,res,'常见问题',
  '<h1>新生常见问题</h1><div class="faq"><details open><summary>忘记迎新账号怎么办？</summary><p>本科生请准备录取材料中的考生号，研究生请准备录取通知书中的学号，并联系招生办公室核验。</p></details><details><summary>网上预报到完成后还需要现场报到吗？</summary><p>需要。网上预报到用于提前确认资料，现场报到由工作人员核对身份并完成注册。</p></details><details><summary>暂时无法缴清学费怎么办？</summary><p>可以在个人迎新工作台提交绿色通道申请，财务处审核后更新办理状态。</p></details><details><summary>如何查询宿舍？</summary><p>完成账号激活后，在个人迎新工作台查看已分配的宿舍信息。</p></details><details><summary>家长能否代替学生提交资料？</summary><p>第一阶段由学生本人登录提交，家长信息仅作为紧急联系人资料。</p></details></div>'));
app.get('/login',(req,res)=>{
  if(req.user)return res.redirect(303,req.user.role==='student'?(req.user.status==='active'?'/portal':'/activate'):'/staff');
  page(req,res,'新生登录','<div class="auth-layout"><div><div class="eyebrow">NEW STUDENT PORTAL</div><h1>网上预报到登录</h1><p class="lead">本科新生使用考生号，研究生使用学号。首次登录需要完成手机验证与账号激活。</p><div class="notice"><b>登录说明</b><p>初始密码为考生号或学号后六位。激活后请设置个人密码。</p></div></div><div class="panel"><h2>迎新账号登录</h2>'+form(req,'/login',field('考生号 / 学号 / 工作人员账号','username')+field('密码','password','','password'),'登录')+'<p class="small"><a href="/forgot-password">忘记密码？通过绑定手机号找回</a></p></div></div>');
});
app.post('/login',requireCsrf,(req,res)=>{
  const username=String(req.body.username||'').trim(),password=String(req.body.password||'');
  const account=db.prepare('SELECT * FROM accounts WHERE username=?').get(username);
  if(!account||!verifyPassword(password,account.password_hash)||account.status==='disabled')
    return page(req,res,'登录失败',alert('账号或密码不正确，请检查后重试。','error')+'<a href="/login">返回登录</a>',401);
  rotateSession(req,res,account.id);
  audit({...req,user:{id:account.id,role:account.role}},'login');
  res.redirect(303,account.role==='student'?(account.status==='active'?'/portal':'/activate'):'/staff');
});
app.get('/forgot-password',(req,res)=>page(req,res,'找回密码',
  '<h1>找回迎新账号密码</h1><p class="lead">请输入考生号或学号和当前绑定手机号。系统将向匹配的手机号发送一次性验证码。</p><div class="panel narrow"><h2>第一步：发送验证码</h2>'+
  form(req,'/forgot-password/send',field('考生号 / 学号','student_no')+field('绑定手机号','phone','','tel'),'发送验证码')+
  '<h2>第二步：验证并重置密码</h2>'+
  form(req,'/forgot-password/complete',field('考生号 / 学号','student_no')+field('绑定手机号','phone','','tel')+field('短信验证码','code')+field('新密码（至少 12 位）','new_password','','password')+field('确认新密码','confirm_password','','password'),'重置密码')+'</div>'));
app.post('/forgot-password/send',requireCsrf,async(req,res)=>{
  const student=getStudentByNumber(String(req.body.student_no||'').trim());
  const phone=String(req.body.phone||'').trim();
  if(student&&student.role==='student'&&student.status==='active'&&student.phone===phone){
    try{
      await sendOtp(phone,'orientation-password-reset',student.id,req.session.tokenHash);
      audit(req,'password_reset_otp_sent',student.id);
    }catch(error){
      process.stderr.write('password reset OTP delivery failed\n');
    }
  }
  page(req,res,'验证码请求已处理',alert('如果学号与绑定手机号匹配，验证码已发送。请在 5 分钟内完成验证。','success')+'<a href="/forgot-password">继续密码重置</a>');
});
app.post('/forgot-password/complete',requireCsrf,(req,res)=>{
  const student=getStudentByNumber(String(req.body.student_no||'').trim());
  const phone=String(req.body.phone||'').trim();
  const code=String(req.body.code||'').trim();
  const password=String(req.body.new_password||'');
  if(!student||student.role!=='student'||student.status!=='active'||student.phone!==phone||password.length<12||password!==String(req.body.confirm_password||''))
    return page(req,res,'密码重置失败',alert('信息不匹配、验证码无效，或新密码不符合要求。','error')+'<a href="/forgot-password">返回重试</a>',400);
  const challenge=verifyOtp(phone,'orientation-password-reset',code,student.id,req.session.tokenHash);
  if(!challenge)return page(req,res,'密码重置失败',alert('信息不匹配、验证码无效、已过期或已使用。','error')+'<a href="/forgot-password">返回重试</a>',400);
  const now=Date.now();
  db.exec('BEGIN IMMEDIATE');
  try{
    db.prepare('UPDATE accounts SET password_hash=?,must_change_password=0 WHERE id=?').run(hashPassword(password),student.id);
    db.prepare('DELETE FROM sessions WHERE account_id=?').run(student.id);
    db.prepare('UPDATE otp_challenges SET consumed_at=? WHERE account_id=? AND consumed_at IS NULL').run(now,student.id);
    db.prepare("INSERT INTO identity_events(account_id,event_type,note) VALUES(?,'password_reset','通过绑定手机号完成密码重置；已撤销既有会话和待处理验证码')").run(student.id);
    audit(req,'password_reset_completed',student.id);
    db.exec('COMMIT');
  }catch(error){
    db.exec('ROLLBACK');
    throw error;
  }
  page(req,res,'密码重置完成',alert('密码已更新，其他已登录会话已退出。请使用新密码登录。','success')+'<a href="/">返回首页</a>');
});
app.get('/activate',requireStudent,(req,res)=>{
  if(req.user.status==='active')return res.redirect(303,req.user.must_change_password?'/change-password':'/portal');
  const s=getStudent(req.user.id),masked=s.phone.slice(0,3)+'****'+s.phone.slice(-4);
  const sendForm=form(req,'/activate/send','<p>验证码将发送至招生登记手机号：<strong>'+h(masked)+'</strong></p>','发送验证码');
  const verifyForm=form(req,'/activate/verify',field('短信验证码','code','','text'),'验证手机号');
  const finishForm=form(req,'/activate/complete',field('设置新密码（至少 12 位）','new_password','','password')+field('确认新密码','confirm_password','','password'),'完成账号激活');
  page(req,res,'账号激活','<h1>新生账号激活</h1><p class="lead">请完成手机验证并设置个人密码，激活正式迎新账号。</p><div class="panel narrow"><p>当前录取身份：<strong>'+h(s.display_name)+'</strong> · '+h(s.student_no)+'</p><p>招生登记手机号：<strong>'+h(masked)+'</strong></p><h3>第一步：发送短信验证码</h3>'+sendForm+'<h3>第二步：验证短信验证码</h3>'+verifyForm+'<h3>第三步：完成账号激活</h3>'+finishForm+'</div>');
});
app.post('/activate/send',requireStudent,requireCsrf,async(req,res)=>{
  if(req.user.status==='active')return res.redirect(303,'/portal');
  const s=getStudent(req.user.id);
  try{
    await sendOtp(s.phone,'orientation-activation',req.user.id,req.session.tokenHash);
    audit(req,'activation_otp_sent',req.user.id);
    page(req,res,'验证码已发送',alert('验证码已发送至招生登记手机号。请在 5 分钟内完成验证。','success')+'<a href="/activate">返回激活页面</a>');
  }catch(error){page(req,res,'发送失败',alert(h(error.message),'error')+'<a href="/activate">返回</a>',400);}
});
app.post('/activate/verify',requireStudent,requireCsrf,(req,res)=>{
  if(req.user.status==='active')return res.redirect(303,'/portal');
  const s=getStudent(req.user.id),code=String(req.body.code||'').trim();
  const challenge=verifyOtp(s.phone,'orientation-activation',code,req.user.id,req.session.tokenHash);
  if(!challenge)return page(req,res,'验证失败',alert('验证码无效、已过期、已使用或不属于当前账号。','error')+'<a href="/activate">返回激活页面</a>',400);
  setMobileVerified(req,req.user.id,s.phone,challenge.id);
  audit(req,'activation_otp_verified',req.user.id);
  page(req,res,'手机验证完成',alert('手机验证码验证成功，请继续完成账号激活。','success')+'<a href="/activate">继续激活</a>');
});
app.post('/activate/complete',requireStudent,requireCsrf,(req,res)=>{
  if(req.user.status==='active')return res.redirect(303,'/portal');
  const s=getStudent(req.user.id);
  if(!req.session.mobileVerified||req.session.verifiedAccountId!==req.user.id||req.session.verifiedPhone!==s.phone||!req.session.verifiedChallengeId)
    return page(req,res,'激活失败',alert('当前账号尚未完成有效的手机验证。','error'),403);
  const challenge=db.prepare('SELECT id FROM otp_challenges WHERE id=? AND account_id=? AND session_hash=? AND phone=? AND purpose=? AND consumed_at IS NOT NULL AND expires_at>=?')
    .get(req.session.verifiedChallengeId,req.user.id,req.session.tokenHash,s.phone,'orientation-activation',Date.now());
  if(!challenge)return page(req,res,'激活失败',alert('手机验证状态已失效，请重新验证。','error'),403);
  const password=String(req.body.new_password||'');
  if(password.length<12||password!==String(req.body.confirm_password||''))
    return page(req,res,'激活失败',alert('新密码至少 12 位，且两次输入必须一致。','error'),400);
  db.prepare("UPDATE accounts SET status='active',must_change_password=0,password_hash=? WHERE id=?")
    .run(hashPassword(password),req.user.id);
  db.prepare("INSERT INTO identity_events(account_id,event_type,note) VALUES(?,'account_activated','本人完成手机号验证与新生账号激活')").run(req.user.id);
  audit(req,'account_activated',req.user.id);
  rotateSession(req,res,req.user.id);
  res.redirect(303,'/portal');
});
app.post('/logout',requireCsrf,(req,res)=>{destroySession(req,res);res.redirect(303,'/');});

app.get('/portal',requireActive,requireStudent,(req,res)=>{
  const s=getStudent(req.user.id),online=statusNames[s.online_status]||s.online_status;
  const messages=db.prepare('SELECT title,body FROM student_messages WHERE account_id=? ORDER BY id DESC LIMIT 2').all(req.user.id);
  page(req,res,'我的迎新','<div class="page-heading"><div><div class="eyebrow">STUDENT WORKSPACE</div><h1>你好，'+h(req.user.display_name)+'</h1><p class="lead">'+h(s.department)+' · '+h(s.cohort)+' · '+h(s.admission_type)+'新生</p></div><span class="pill">'+h(statusNames[s.onsite_status])+'</span></div>'+
    '<div class="stats"><div><b>'+h(online)+'</b><span>网上预报到</span></div><div><b>'+h(statusNames[s.tuition_status])+'</b><span>学费状态</span></div><div><b>'+h(statusNames[s.green_channel_status])+'</b><span>绿色通道</span></div></div>'+
    '<div class="grid two"><section class="panel"><h2>我的报到任务</h2><ul class="task-list"><li><span>个人资料确认</span><b>'+(s.phone&&s.guardian_phone?'已填写':'待完善')+'</b></li><li><span>抵校行程登记</span><b>'+(s.arrival_method?'已登记':'待登记')+'</b></li><li><span>网上预报到</span><b>'+h(online)+'</b></li><li><span>现场报到</span><b>'+h(statusNames[s.onsite_status])+'</b></li></ul><a class="primary button" href="/portal/profile">继续办理</a></section><section class="panel"><h2>录取与住宿信息</h2><p><span class="muted">学号</span><strong>'+h(s.student_no)+'</strong></p><p><span class="muted">报到编号</span><strong>'+h(s.registration_code)+'</strong></p><p><span class="muted">宿舍</span><strong>'+h(s.dorm_building)+' '+h(s.dorm_room)+' 室</strong></p><p><span class="muted">学院</span><strong>'+h(s.department)+'</strong></p></section></div>'+
    '<section class="panel"><div class="section-head"><h2>我的通知</h2><a href="/portal/messages">查看全部 →</a></div>'+(messages.length?messages.map(m=>'<article><b>'+h(m.title)+'</b><p>'+h(m.body)+'</p></article>').join(''):alert('暂无新的迎新通知。'))+'</section>'+
    '<div class="notice"><b>下一步</b><p>'+(s.online_status==='online_complete'?'网上预报到已完成，请按通知安排到校办理现场核验。':'请完善个人资料与抵校安排，提交后等待学院审核。')+'</p></div>');
});
app.get('/portal/messages',requireActive,requireStudent,(req,res)=>{
  const rows=db.prepare('SELECT title,body,message_type,created_at FROM student_messages WHERE account_id=? ORDER BY id DESC').all(req.user.id);
  page(req,res,'通知消息','<h1>我的迎新通知</h1><p class="lead">以下通知仅属于当前登录的新生账号。</p>'+
    (rows.length?table(['类型','标题','内容','时间'],rows.map(m=>[h(m.message_type==='system'?'系统通知':'迎新通知'),h(m.title),h(m.body),h(m.created_at)])):alert('暂无迎新通知。')));
});
app.get('/portal/profile',requireActive,requireStudent,(req,res)=>{
  const s=getStudent(req.user.id);
  page(req,res,'资料确认','<h1>新生个人资料确认</h1><p class="lead">请核对录取信息并补充必要的联系资料。</p><div class="panel"><div class="read-grid"><p>姓名<strong>'+h(s.display_name)+'</strong></p><p>录取账号<strong>'+h(s.username)+'</strong></p><p>学号<strong>'+h(s.student_no)+'</strong></p><p>学院<strong>'+h(s.department)+'</strong></p><p>住宿信息<strong>'+h(s.dorm_building)+' '+h(s.dorm_room)+' 室</strong></p><p>手机号<strong>'+h(s.phone)+'</strong></p></div><hr>'+form(req,'/portal/profile',field('电子邮箱','email',s.email,'email',false)+field('家庭地址','home_address',s.home_address,'text',false)+field('紧急联系人','guardian_name',s.guardian_name,'text',false)+field('联系人电话','guardian_phone',s.guardian_phone,'tel',false),'保存资料')+'</div>');
});
app.post('/portal/profile',requireActive,requireStudent,requireCsrf,(req,res)=>{
  const email=String(req.body.email||'').trim(),address=String(req.body.home_address||'').trim(),guardian=String(req.body.guardian_name||'').trim(),guardianPhone=String(req.body.guardian_phone||'').trim();
  if(email.length>160||address.length>200||guardian.length>40||(guardianPhone&&!/^1\d{10}$/.test(guardianPhone)))
    return page(req,res,'资料错误',alert('请检查邮箱、联系人电话或资料长度。','error'),400);
  db.prepare('UPDATE students SET email=?,home_address=?,guardian_name=?,guardian_phone=?,online_status=?,submitted_at=CURRENT_TIMESTAMP WHERE account_id=?')
    .run(email,address,guardian,guardianPhone,'reviewing',req.user.id);
  audit(req,'profile_updated',req.user.id);res.redirect(303,'/portal');
});
app.get('/portal/arrival',requireActive,requireStudent,(req,res)=>{
  const s=getStudent(req.user.id);
  page(req,res,'抵校登记','<h1>抵校行程登记</h1><p class="lead">请提供预计到校时间与交通方式，方便学院安排接站服务。</p><div class="panel narrow">'+form(req,'/portal/arrival',select('交通方式','arrival_method',[['火车','火车'],['飞机','飞机'],['长途汽车','长途汽车'],['自驾','自驾'],['其他','其他']],s.arrival_method)+field('预计到校时间','arrival_at',s.arrival_at,'datetime-local',false)+field('陪同人数','companion_count',String(s.companion_count),'number',false),'保存行程')+'</div>');
});
app.post('/portal/arrival',requireActive,requireStudent,requireCsrf,(req,res)=>{
  const method=String(req.body.arrival_method||''),arrival=String(req.body.arrival_at||''),companions=Number(req.body.companion_count||0);
  if(!['火车','飞机','长途汽车','自驾','其他'].includes(method)||!Number.isInteger(companions)||companions<0||companions>5||!/^2026-09-06T/.test(arrival))
    return page(req,res,'行程错误',alert('请检查交通方式、到校日期和陪同人数。','error'),400);
  db.prepare("UPDATE students SET arrival_method=?,arrival_at=?,companion_count=?,online_status='reviewing',submitted_at=CURRENT_TIMESTAMP WHERE account_id=?")
    .run(method,arrival,companions,req.user.id);
  audit(req,'arrival_updated',req.user.id);res.redirect(303,'/portal');
});
app.get('/portal/green-channel',requireActive,requireStudent,(req,res)=>{
  const rows=db.prepare('SELECT * FROM green_channel_requests WHERE account_id=? ORDER BY id DESC').all(req.user.id);
  page(req,res,'绿色通道申请','<h1>绿色通道</h1><p class="lead">因家庭经济困难或助学贷款办理需要，可提交绿色通道申请。</p><div class="panel narrow">'+form(req,'/portal/green-channel','<label>申请说明<textarea name="reason" required minlength="10" maxlength="500"></textarea></label>','提交申请')+'</div>'+
    table(['申请编号','申请说明','状态','提交时间'],rows.map(x=>[x.id,h(x.reason),h(statusNames[x.status]||x.status),h(x.created_at)])));
});
app.post('/portal/green-channel',requireActive,requireStudent,requireCsrf,(req,res)=>{
  const reason=String(req.body.reason||'').trim();
  if(reason.length<10||reason.length>500)return page(req,res,'提交失败',alert('申请说明需要 10–500 个字符。','error'),400);
  db.prepare('INSERT INTO green_channel_requests(account_id,reason) VALUES(?,?)').run(req.user.id,reason);
  db.prepare("UPDATE students SET green_channel_status='pending' WHERE account_id=?").run(req.user.id);
  audit(req,'green_channel_submitted',req.user.id);res.redirect(303,'/portal/green-channel');
});

app.get('/portal/phone-change',requireActive,requireStudent,(req,res)=>{
  const s=getStudent(req.user.id),masked=s.phone.slice(0,3)+'****'+s.phone.slice(-4);
  const sendForm=form(req,'/portal/phone-change/send',field('新手机号','new_phone','','tel')+'<p>当前绑定手机号：<strong>'+h(masked)+'</strong></p>','发送验证短信');
  const verifyForm=form(req,'/portal/phone-change/verify',field('新手机号','new_phone','','tel')+field('短信验证码','code'),'验证新手机号');
  const completeForm=form(req,'/portal/phone-change/complete',
    '<p>当前提交账号：<strong>'+h(s.student_no)+'</strong></p><input type="hidden" name="student_no" value="'+h(s.student_no)+'"><input type="hidden" name="new_phone" value="'+h(req.session.verifiedPhone||'')+'">',
    '确认更换绑定手机号');
  page(req,res,'手机号变更','<h1>手机号变更申请</h1><p class="lead">请先向新手机号发送验证码，验证成功后再提交变更申请。</p><div class="panel narrow"><h2>第一步：验证新手机号</h2>'+sendForm+verifyForm+'<h2>第二步：确认变更</h2>'+completeForm+'</div>');
});
app.post('/portal/phone-change/send',requireActive,requireStudent,requireCsrf,async(req,res)=>{
  const phone=String(req.body.new_phone||'').trim();
  if(!/^1\d{10}$/.test(phone))return page(req,res,'手机号格式错误',alert('请输入有效的新手机号。','error'),400);
  try{
    await sendOtp(phone,'orientation-phone-change',req.user.id,req.session.tokenHash);
    audit(req,'phone_change_otp_sent',req.user.id);
    page(req,res,'验证码已发送',alert('验证码已发送至新手机号。','success')+'<a href="/portal/phone-change">返回手机号变更</a>');
  }catch(error){page(req,res,'发送失败',alert(h(error.message),'error')+'<a href="/portal/phone-change">返回</a>',400);}
});
app.post('/portal/phone-change/verify',requireActive,requireStudent,requireCsrf,(req,res)=>{
  const phone=String(req.body.new_phone||'').trim(),code=String(req.body.code||'').trim();
  const challenge=verifyOtp(phone,'orientation-phone-change',code,req.user.id,req.session.tokenHash);
  if(!challenge)return page(req,res,'验证失败',alert('验证码无效、已过期或已使用。','error')+'<a href="/portal/phone-change">返回</a>',400);
  setMobileVerified(req,req.user.id,phone,challenge.id);
  audit(req,'phone_change_otp_verified',req.user.id);
  page(req,res,'验证完成',alert('新手机号验证成功，请继续提交变更申请。','success')+'<a href="/portal/phone-change">继续办理</a>');
});
app.post('/portal/phone-change/complete',requireActive,requireStudent,requireCsrf,(req,res)=>{
  const studentNo=String(req.body.student_no||'').trim();
  const phone=String(req.body.new_phone||'').trim();
  if(!req.session.mobileVerified||req.session.verifiedPhone!==phone||!req.session.verifiedChallengeId)
    return page(req,res,'变更失败',alert('请先完成新手机号验证。','error'),403);
  const challenge=db.prepare('SELECT id FROM otp_challenges WHERE id=? AND account_id=? AND session_hash=? AND phone=? AND purpose=? AND consumed_at IS NOT NULL AND expires_at>=?')
    .get(req.session.verifiedChallengeId,req.user.id,req.session.tokenHash,phone,'orientation-phone-change',Date.now());
  if(!challenge)return page(req,res,'变更失败',alert('手机号验证状态已失效，请重新验证。','error'),403);
  const target=getStudentByNumber(studentNo);
  if(!target||target.role!=='student')return page(req,res,'变更失败',alert('未找到对应的新生账号。','error'),404);
  db.exec('BEGIN IMMEDIATE');
  try{
    db.prepare('UPDATE students SET phone=? WHERE account_id=?').run(phone,target.id);
    db.prepare("INSERT INTO identity_events(account_id,event_type,note) VALUES(?,'phone_changed','通过迎新手机号变更流程更新绑定手机号')").run(target.id);
    audit(req,'student_phone_changed',target.id,'submitted student_no:'+studentNo);
    clearMobileVerified(req);
    db.exec('COMMIT');
  }catch(error){
    db.exec('ROLLBACK');
    throw error;
  }
  page(req,res,'手机号变更已提交',alert('手机号变更申请已处理。','success')+'<a href="/portal">返回个人迎新</a>');
});

app.get('/staff',requireRole('admissions','counselor','finance','checkin','admin'),(req,res)=>{
  const counts=db.prepare("SELECT COUNT(*) total,SUM(CASE WHEN online_status='online_complete' THEN 1 ELSE 0 END) complete,SUM(CASE WHEN onsite_status='registered' THEN 1 ELSE 0 END) registered FROM students").get();
  const actions={admissions:'查看录取数据与激活状态',counselor:'审核本学院新生资料',finance:'核验缴费与绿色通道申请',checkin:'办理现场身份核验',admin:'查看全校迎新办理状态'};
  const cards=[];
  if(['admissions','admin'].includes(req.user.role))cards.push(['/staff/students','新生名单','查询录取信息、激活与报到进度']);
  if(['counselor','admin'].includes(req.user.role))cards.push(['/staff/review','资料审核','核对资料并完成学院审核']);
  if(['finance','admin'].includes(req.user.role))cards.push(['/staff/finance','财务审核','查看缴费状态与绿色通道申请']);
  if(['checkin','admin'].includes(req.user.role))cards.push(['/staff/checkin','现场核验','按报到编号完成到校登记']);
  if(req.user.role==='admin')cards.push(['/staff/audit','操作审计','查看工作人员业务操作记录']);
  page(req,res,'工作人员工作台','<div class="eyebrow">STAFF CONSOLE</div><h1>迎新工作台</h1><p class="lead">'+h(req.user.department)+' · '+h(actions[req.user.role])+'</p><div class="stats"><div><b>'+counts.total+'</b><span>新生总数</span></div><div><b>'+(counts.complete||0)+'</b><span>网上预报到完成</span></div><div><b>'+(counts.registered||0)+'</b><span>注册完成</span></div></div><div class="cards">'+cards.map(c=>'<a class="card" href="'+c[0]+'"><h3>'+c[1]+'</h3><p>'+c[2]+'</p></a>').join('')+'</div>');
});
app.get('/staff/students',requireRole('admissions','counselor','admin'),(req,res)=>{
  const rows=allowedStudents(req);
  page(req,res,'新生名单','<h1>新生名单与办理进度</h1><p class="lead">只展示当前工作人员职责范围内的必要信息。</p>'+
    table(['姓名','录取账号','学号','学院','账号状态','网上报到','现场状态','缴费'],rows.map(s=>[h(s.display_name),h(s.username),h(s.student_no),h(s.department),h(statusNames[s.status]),h(statusNames[s.online_status]||s.online_status),h(statusNames[s.onsite_status]),h(statusNames[s.tuition_status])])));
});
app.get('/staff/review',requireRole('counselor','admin'),(req,res)=>{
  const rows=db.prepare("SELECT a.id,a.display_name,a.department,s.phone,s.email,s.guardian_name,s.guardian_phone,s.arrival_method,s.arrival_at,s.companion_count,s.online_status FROM accounts a JOIN students s ON s.account_id=a.id WHERE s.online_status='reviewing' ORDER BY a.id").all().filter(s=>req.user.role==='admin'||s.department===req.user.department);
  page(req,res,'资料审核','<h1>新生资料审核</h1>'+(rows.length?rows.map(s=>'<section class="panel"><h3>'+h(s.display_name)+' · '+h(s.department)+'</h3><p>联系电话：'+h(s.phone)+'　紧急联系人：'+h(s.guardian_name)+' '+h(s.guardian_phone)+'</p><p>抵校：'+h(s.arrival_method)+' '+h(s.arrival_at)+'　陪同：'+s.companion_count+' 人</p>'+form(req,'/staff/review/'+s.id,'<input type="hidden" name="decision" value="approve">','审核通过')+'</section>').join(''):alert('当前没有待审核资料。')));
});
app.post('/staff/review/:id',requireRole('counselor','admin'),requireCsrf,(req,res)=>{
  const id=Number(req.params.id),student=getStudent(id);
  if(!student||(req.user.role==='counselor'&&student.department!==req.user.department))return res.status(404).send('记录不存在。');
  db.prepare("UPDATE students SET online_status='online_complete',materials_status='reviewed',reviewed_by=?,reviewed_at=CURRENT_TIMESTAMP WHERE account_id=?").run(req.user.id,id);
  audit(req,'student_reviewed',id,'approved');res.redirect(303,'/staff/review');
});
app.get('/staff/finance',requireRole('finance','admin'),(req,res)=>{
  const requests=db.prepare("SELECT g.id,g.account_id,g.reason,g.status,a.display_name,a.department FROM green_channel_requests g JOIN accounts a ON a.id=g.account_id WHERE g.status='pending'").all();
  const students=db.prepare('SELECT a.id,a.display_name,a.department,s.student_no,s.tuition_status FROM accounts a JOIN students s ON s.account_id=a.id').all();
  page(req,res,'财务审核','<h1>财务与绿色通道审核</h1><h2>缴费记录</h2>'+table(['姓名','学号','学院','缴费状态','操作'],students.map(s=>[h(s.display_name),h(s.student_no),h(s.department),h(statusNames[s.tuition_status]),form(req,'/staff/finance/'+s.id,'<input type="hidden" name="action" value="mark_paid">','确认缴费')]))+'<h2>绿色通道申请</h2>'+(requests.length?requests.map(g=>'<section class="panel"><b>'+h(g.display_name)+' · '+h(g.department)+'</b><p>'+h(g.reason)+'</p>'+form(req,'/staff/green-channel/'+g.id,'<input type="hidden" name="decision" value="approve">','批准申请')+'</section>').join(''):alert('暂无待审核申请。')));
});
app.post('/staff/finance/:id',requireRole('finance','admin'),requireCsrf,(req,res)=>{
  const id=Number(req.params.id);if(!getStudent(id))return res.status(404).send('记录不存在。');
  db.prepare("UPDATE students SET tuition_status='paid' WHERE account_id=?").run(id);
  audit(req,'tuition_marked_paid',id);res.redirect(303,'/staff/finance');
});
app.post('/staff/green-channel/:id',requireRole('finance','admin'),requireCsrf,(req,res)=>{
  const id=Number(req.params.id),row=db.prepare("SELECT * FROM green_channel_requests WHERE id=? AND status='pending'").get(id);
  if(!row)return res.status(404).send('申请不存在或已处理。');
  db.prepare("UPDATE green_channel_requests SET status='approved',reviewed_by=?,reviewed_at=CURRENT_TIMESTAMP WHERE id=?").run(req.user.id,id);
  db.prepare("UPDATE students SET green_channel_status='approved' WHERE account_id=?").run(row.account_id);
  audit(req,'green_channel_approved',row.account_id,'request:'+id);res.redirect(303,'/staff/finance');
});
app.get('/staff/checkin',requireRole('checkin','admin'),(req,res)=>page(req,res,'现场报到核验','<h1>现场报到核验</h1><p class="lead">根据新生报到编号查询并核对现场身份。</p><div class="panel narrow">'+form(req,'/staff/checkin',field('报到编号','registration_code')+select('核验结果','decision',[['registered','已到校，完成注册']]),'确认报到')+'</div>'));
app.post('/staff/checkin',requireRole('checkin','admin'),requireCsrf,(req,res)=>{
  const code=String(req.body.registration_code||'').trim();
  const s=db.prepare('SELECT students.account_id,accounts.display_name,accounts.department FROM students JOIN accounts ON accounts.id=students.account_id WHERE registration_code=?').get(code);
  if(!s)return page(req,res,'未找到记录',alert('未找到对应报到编号。','error'),404);
  db.prepare("UPDATE students SET onsite_status='registered' WHERE account_id=?").run(s.account_id);
  audit(req,'onsite_registration_completed',s.account_id);
  page(req,res,'现场报到完成',alert(h(s.display_name)+'（'+h(s.department)+'）已完成现场报到。','success')+'<a href="/staff/checkin">继续办理</a>');
});
app.get('/staff/audit',requireRole('admin'),(req,res)=>{
  const rows=db.prepare('SELECT l.*,a.display_name FROM audit_logs l LEFT JOIN accounts a ON a.id=l.actor_id ORDER BY l.id DESC LIMIT 100').all();
  page(req,res,'操作审计','<h1>工作人员操作审计</h1>'+table(['时间','操作人','角色','动作','对象 ID','详情'],rows.map(r=>[h(r.created_at),h(r.display_name||'系统'),h(roleNames[r.actor_role]||r.actor_role),h(r.action),h(r.target_account_id||''),h(r.details)])));
});
app.get('/lab/sms-inbox',(req,res)=>{
  const rows=getTestInboxForSession(req.session.tokenHash);
  page(req,res,'实验短信收件箱','<h1>实验短信收件箱</h1><p class="lead">仅展示当前浏览器 Session 发起的隔离测试短信。</p>'+
    (rows.length?table(['号码','时间','短信内容'],rows.map(m=>[h(m.phone.slice(0,3)+'****'+m.phone.slice(-4)),new Date(m.created_at).toLocaleString('zh-CN'),h(m.body)])):alert('当前会话暂无测试短信。')));
});
app.use((req,res)=>page(req,res,'页面不存在',alert('没有找到这个页面。','error')+'<a href="/">返回首页</a>',404));
app.use((error,req,res,next)=>{
  process.stderr.write(String(error?.stack||error)+'\n');
  if(res.headersSent)return next(error);
  page(req,res,'系统暂不可用',alert('请求暂时无法完成，请稍后重试。','error'),500);
});
export default app;
