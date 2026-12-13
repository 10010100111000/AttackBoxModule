import hashlib,uuid,base64
from functools import wraps
from urllib.parse import quote_plus,urlparse
import mysql.connector
from flask import Flask,request,redirect,render_template_string,session,flash,url_for
from flask_session import Session
from werkzeug.security import check_password_hash,generate_password_hash

DB={"host":"127.0.0.1","database":"app","user":"diego","password":"dCb#1!x0%gjq"}
app=Flask(__name__)
app.config.update(SECRET_KEY="forgot-helpdesk-session-secret",SESSION_TYPE="filesystem",SESSION_FILE_DIR="/var/lib/forgot/sessions",SESSION_PERMANENT=True,SESSION_USE_SIGNER=False,SESSION_COOKIE_NAME="session",SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE="Lax",SESSION_REFRESH_EACH_REQUEST=True)
Session(app)
CSS="""<style>body{margin:0;background:#f7f9fb;color:#192b3c;font:15px/1.6 Arial,sans-serif}.top{background:white;border-bottom:1px solid #e5ebf0;padding:20px max(calc((100% - 1100px)/2),24px);display:flex;gap:24px}.top a{color:#176b87;text-decoration:none}.brand{font-size:20px;font-weight:bold;margin-right:auto}.wrap{max-width:1100px;margin:55px auto;padding:0 20px}.eyebrow{font-size:10px;letter-spacing:2px;color:#176b87;font-weight:bold}.hero,.two{display:grid;grid-template-columns:1fr 1fr;gap:45px;align-items:center}.hero h1,.two h1{font-size:48px;line-height:1.1}.hero em{color:#176b87}.card,.panel,.tile{background:white;border:1px solid #e5ebf0;border-radius:10px;padding:26px}.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:35px 0}.tile{color:#192b3c;text-decoration:none}.tile p,.muted{color:#718092}.btn{display:inline-block;background:#176b87;color:white!important;padding:11px 17px;border:0;border-radius:6px;text-decoration:none;cursor:pointer}.icon{color:#176b87;font-size:22px}form{display:grid;gap:14px;margin-top:20px}label{display:grid;gap:6px;font-size:12px;font-weight:bold}input,textarea,select{padding:11px;border:1px solid #dce4ea;border-radius:6px;font:inherit}.notice,.flash{padding:12px;background:#eff7fa;border:1px solid #d8eaf0;border-radius:6px;margin:12px 0}.flash.error{color:#934b45;background:#fff4f2}.row{padding:17px 0;border-bottom:1px solid #e5ebf0}.status{color:#28815c;font-size:11px;margin-left:15px}.footer{padding:24px max(calc((100% - 1100px)/2),24px);background:white;border-top:1px solid #e5ebf0;color:#718092}@media(max-width:720px){.hero,.two,.grid{grid-template-columns:1fr}.top{flex-wrap:wrap}.wrap{margin:30px auto}}</style>"""
BASE="""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{{title}} · Forgot Helpdesk</title>"""+CSS+"""<!-- Support migration account reference: robert-dev-10090 --></head><body><header class="top"><a class="brand" href="/">Forgot Helpdesk</a><a href="/">Home</a><a href="/about">About</a><a href="/help">Help Center</a><a href="/status">Status</a>{% if current_user %}<span class="account">Logged In As {{current_user}}</span><a href="/home">Workspace</a><a href="/logout">Sign out</a>{% else %}<a href="/login">Sign in</a><a href="/forgot">Reset password</a>{% endif %}</header><main class="wrap">{% with msgs=get_flashed_messages(with_categories=true) %}{% for cat,msg in msgs %}<div class="flash {{cat}}">{{msg}}</div>{% endfor %}{% endwith %}{{body|safe}}</main><footer class="footer">Forgot Helpdesk · Support that keeps your team moving.</footer></body></html>"""
def page(title,body): return render_template_string(BASE,title=title,body=body,current_user=session.get("user"))
def db(): return mysql.connector.connect(**DB)
def login_required(fn):
 @wraps(fn)
 def wrapped(*a,**kw):
  if "user" not in session: return redirect(url_for("login",next=request.path))
  session.permanent=True
  return fn(*a,**kw)
 return wrapped
@app.before_request
def refresh_session():
 if "user" in session: session.permanent=True
@app.route("/")
def index():
 body="""<section class="hero"><div><div class="eyebrow">SUPPORT CENTER · ALWAYS HERE TO HELP</div><h1>How can we<br><em>help you today?</em></h1><p class="muted">Find answers, manage support requests and keep your account up to date with the Forgot Helpdesk.</p><a class="btn" href="/login">Open your workspace →</a></div><div class="card"><div class="eyebrow">SUPPORT OVERVIEW · LIVE</div><h2 style="font-size:40px">24/7</h2><p class="muted">Ticket intake and account assistance</p><hr><div class="two"><div><b>4.8/5</b><br><small>Customer rating</small></div><div><b>15 min</b><br><small>Average first reply</small></div></div></div></section><div class="eyebrow">GET STARTED</div><h2>Support, without the runaround.</h2><section class="grid"><a class="tile" href="/login"><span class="icon">▤</span><h3>My tickets</h3><p>Review requests and follow updates from the support team.</p></a><a class="tile" href="/forgot"><span class="icon">⌁</span><h3>Account recovery</h3><p>Request a password reset if you cannot access your account.</p></a><a class="tile" href="/help"><span class="icon">?</span><h3>Help center</h3><p>Read answers to common account and support questions.</p></a></section>"""
 return page("Support Center",body)
@app.route("/about")
def about(): return page("About","<section class='panel'><div class='eyebrow'>ABOUT FORGOT</div><h1>Support built around people.</h1><p>Forgot Helpdesk brings account assistance, issue tracking and administrator review into one place.</p><h2>How we work</h2><p>Our support team reviews requests, follows up with customers and coordinates technical issues with the infrastructure group.</p></section>")
@app.route("/help")
def help_page(): return page("Help Center","<section class='panel'><div class='eyebrow'>HELP CENTER</div><h1>Answers to common questions.</h1><h3>How do I reset my password?</h3><p>Open Account Recovery, enter your username and follow the reset process.</p><h3>Where can I find support requests?</h3><p>Sign in and open My Tickets to see requests associated with your account.</p><h3>What does an administrator review do?</h3><p>A review request asks the support administrator to inspect a related helpdesk page or ticket.</p></section>")
@app.route("/status")
def status_page(): return page("Service Status","<section class='panel'><div class='eyebrow'>SERVICE STATUS</div><h1>All systems operational.</h1><div class='row'>Helpdesk portal <span class='status'>Operational</span></div><div class='row'>Account recovery <span class='status'>Operational</span></div><div class='row'>Ticket processing <span class='status'>Operational</span></div><div class='row'>Administrator review <span class='status'>Operational</span></div></section>")
@app.route("/login",methods=["GET","POST"])
def login():
 if request.method=="POST":
  u=request.form.get("username","").strip(); p=request.form.get("password",""); c=db()
  try: cur=c.cursor(); cur.execute("SELECT password FROM users WHERE username=%s",(u,)); row=cur.fetchone()
  finally: c.close()
  if row and check_password_hash(row[0],p): session.clear(); session["user"]=u; session.permanent=True; return redirect("/home")
  flash("Invalid Credentials","error")
 return page("Sign in","<section class='two'><div><div class='eyebrow'>YOUR SUPPORT, IN ONE PLACE</div><h1>Welcome back.</h1><p class='muted'>Sign in to view tickets, follow up with the team and manage your account.</p></div><div class='card'><h2>Sign in to your account</h2><form method='post'><label>Username<input name='username' required></label><label>Password<input name='password' type='password' required></label><button class='btn'>Sign in</button></form><p><a href='/forgot'>Forgot your password?</a> · <a href='/help'>Need help?</a></p></div></section>")
@app.route("/logout")
def logout(): session.clear(); flash("You have been signed out.","success"); return redirect("/")
@app.route("/forgot",methods=["GET","POST"])
def forgot():
 u=request.args.get("username") or request.form.get("username",""); msg=""
 if u:
  c=db()
  try:
   cur=c.cursor(); cur.execute("SELECT username FROM users WHERE username=%s",(u,)); exists=cur.fetchone()
   if u=="admin": msg="Admin password can't be reset"
   elif exists:
    nonce=uuid.uuid4().hex
    token=base64.b64encode(hashlib.sha512((u+"dcFd034sd@$(%*!Jcve85#2)4$@*^"+nonce).encode()).digest()).decode()
    link="http://"+request.headers.get("Host","forgot.trytopwn.test")+"/reset?token="+quote_plus(token)
    cur.execute("INSERT INTO forgot(token,link,nonce,username) VALUES(%s,%s,%s,%s)",(token,link,nonce,u)); c.commit()
    msg="Password reset link has been sent to user inbox. Please use the link to reset your password"
   else: msg="Invalid Username"
  finally: c.close()
 note=f"<div class='notice'>{msg}</div>" if msg else ""
 return page("Account Recovery",f"<section class='two'><div><div class='eyebrow'>ACCOUNT RECOVERY</div><h1>Let's get you back in.</h1><p class='muted'>Request a password reset link for your helpdesk account.</p></div><div class='card'><h2>Recover your account</h2>{note}<form method='get'><label>Username<input name='username' required></label><button class='btn'>Request reset link</button></form><p><a href='/login'>Return to sign in</a></p></div></section>")
@app.route("/reset",methods=["GET","POST"])
def reset():
 token=request.args.get("token","")
 if not token: return redirect("/forgot")
 c=db()
 try:
  cur=c.cursor(); cur.execute("SELECT username FROM forgot WHERE token=%s",(token,)); row=cur.fetchone()
  if not row: return page("Reset Link","<section class='panel'><h2>Link unavailable</h2><p>This reset link is invalid or has already been used.</p><a href='/forgot'>Request another link</a></section>")
  if request.method=="POST":
   p=request.form.get("password",""); confirm=request.form.get("confirm","")
   if len(p)<8 or p!=confirm: flash("Passwords must match and contain at least eight characters.","error")
   else:
    cur.execute("UPDATE users SET password=%s WHERE username=%s",(generate_password_hash(p),row[0])); cur.execute("DELETE FROM forgot WHERE token=%s",(token,)); c.commit()
    return page("Password Updated","<section class='panel'><h2>Password updated</h2><p>Your password has been updated.</p><a href='/login'>Continue to sign in</a></section>")
 finally: c.close()
 return page("Set a New Password","<section class='two'><div><div class='eyebrow'>SECURE YOUR ACCOUNT</div><h1>A fresh start begins here.</h1></div><div class='card'><h2>Choose a new password</h2><form method='post'><label>New password<input name='password' type='password' minlength='8' required></label><label>Confirm password<input name='confirm' type='password' minlength='8' required></label><button class='btn'>Update password</button></form></div></section>")
@app.route("/home")
@login_required
def home(): return page("Workspace",f"<section class='panel'><div class='eyebrow'>CUSTOMER WORKSPACE</div><h1>Good to see you, {session.get('user')}.</h1><div class='grid'><a class='tile' href='/tickets'>My tickets</a><a class='tile' href='/escalate'>Request a review</a><a class='tile' href='/help'>Help center</a></div></section>")
@app.route("/tickets",defaults={"path":""})
@app.route("/tickets/<path:path>")
@login_required
def tickets(path):
 c=db()
 try: cur=c.cursor(dictionary=True); cur.execute("SELECT id,subject,body,status FROM tickets ORDER BY id DESC"); rows=cur.fetchall()
 finally: c.close()
 items="".join(f"<div class='row'><b>#{r['id']} · {r['subject']}</b><span class='status'>{r['status']}</span><p>{r['body']}</p></div>" for r in rows)
 return page("My Tickets",f"<section class='panel'><div class='eyebrow'>CUSTOMER WORKSPACE</div><h1>My support tickets</h1>{items or '<p class=muted>No tickets yet.</p>'}<a class='btn' href='/escalate'>Request a review</a></section>")
def allowed_url(value):
 p=urlparse(value); host=(p.hostname or "").lower(); own=request.host.split(":",1)[0].lower()
 return p.scheme=="http" and p.port is None and host in {own,"127.0.0.1","localhost"} and p.path.startswith("/")
@app.route("/escalate",methods=["GET","POST"])
@login_required
def escalate():
 if request.method=="POST":
  submitter=session.get("user",""); issue=request.form.get("issue","").strip(); link=request.form.get("link","").strip(); reason=request.form.get("reason","").strip()
  if not allowed_url(link): flash("This request can't be reviewed since the issue link is flagged","error")
  elif not reason or not issue: flash("Please provide both a reason and an issue description.","error")
  else:
   c=db()
   try: cur=c.cursor(); cur.execute("INSERT INTO escalate(`user`,issue,link,reason) VALUES(%s,%s,%s,%s)",(submitter,issue,link,reason)); c.commit()
   finally: c.close()
   flash("Your request has been queued for administrator review.","success"); return redirect("/escalate")
 return page("Request a Review","<section class='panel'><div class='eyebrow'>SUPPORT WORKFLOW</div><h1>Request an administrator review</h1><form method='post'><label>Issue<select name='issue'><option>Unable to export monthly report</option><option>Account profile update</option><option>Dashboard access</option><option>Support portal question</option></select></label><label>Issue link<input name='link' type='url' placeholder='http://forgot.trytopwn.test/tickets' required></label><label>Reason<textarea name='reason' rows='4' required></textarea></label><button class='btn'>Submit for review</button></form></section>")
@app.route("/admin_tickets",defaults={"path":""})
@app.route("/admin_tickets/<path:path>")
@login_required
def admin_tickets(path):
 if session.get("user")!="admin": return redirect("/home?err=ACCESS_DENIED")
 c=db()
 try: cur=c.cursor(dictionary=True); cur.execute("SELECT * FROM admin_tickets ORDER BY id DESC"); rows=cur.fetchall()
 finally: c.close()
 items="".join(f"<div class='row'><b>ADMIN-{r['id']:04d} · {r['subject']}</b><p>{r['message']}</p><details><summary>Internal review notes</summary><p>{r['internal_note']}</p></details></div>" for r in rows)
 return page("Administrator Review",f"<section class='panel'><div class='eyebrow'>ADMINISTRATOR WORKSPACE</div><h1>Escalated support tickets</h1>{items}</section>")
@app.errorhandler(404)
def not_found(_e): return page("404","<section class='panel'><h1>404</h1><p>The requested helpdesk page could not be found.</p><a href='/'>Return home</a></section>"),404
if __name__=="__main__": app.run(host="127.0.0.1",port=8080,threaded=True)
