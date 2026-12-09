from __future__ import annotations
import base64, json, os, shutil, subprocess, tempfile, urllib.error, urllib.request
from pathlib import Path
BASE="http://127.0.0.1:3000"
USER="developer"
PASSWORD="25282528"
APP=Path("/opt/app")
CONFIG=Path("/usr/local/share/titanic/docker-config")
def api(path,method="GET",payload=None):
    headers={"Accept":"application/json","Authorization":"Basic "+base64.b64encode(f"{USER}:{PASSWORD}".encode()).decode()}
    data=None if payload is None else json.dumps(payload).encode()
    if data is not None: headers["Content-Type"]="application/json"
    req=urllib.request.Request(BASE+path,data=data,headers=headers,method=method)
    try:
        with urllib.request.urlopen(req,timeout=15) as res:
            body=res.read()
            return res.status,json.loads(body) if body else {}
    except urllib.error.HTTPError as err:
        body=err.read()
        if err.code in (404,409): return err.code,json.loads(body) if body else {}
        raise
def ensure_repo(name,description,private=False):
    status,repo=api(f"/api/v1/repos/{USER}/{name}")
    if status==404:
        status,_=api("/api/v1/user/repos","POST",{"name":name,"description":description,"private":private,"auto_init":False,"default_branch":"main"})
        if status not in (201,409): raise RuntimeError("could not create repository "+name)
    elif status==200 and bool(repo.get("private"))!=private:
        status,_=api(f"/api/v1/repos/{USER}/{name}","PATCH",{"private":private})
        if status!=200: raise RuntimeError("could not set repository visibility "+name)
def git(args,cwd,env):
    subprocess.run(args,cwd=cwd,env=env,check=True,capture_output=True,text=True)
def push(name,description,populate,private=False):
    ensure_repo(name,description,private)
    remote=f"http://{USER}:{PASSWORD}@127.0.0.1:3000/{USER}/{name}.git"
    with tempfile.TemporaryDirectory(prefix="titanic-repo-") as tmp:
        work=Path(tmp)
        populate(work)
        env=os.environ.copy()
        env["GIT_TERMINAL_PROMPT"]="0"
        git(["git","init","--initial-branch=main"],work,env)
        git(["git","config","user.name",USER],work,env)
        git(["git","config","user.email","developer@titanic.trytopwn.test"],work,env)
        git(["git","add","-A"],work,env)
        git(["git","commit","-m","Initial project snapshot"],work,env)
        refs=subprocess.run(["git","ls-remote",remote],env=env,check=True,capture_output=True,text=True)
        if not refs.stdout.strip(): git(["git","push",remote,"HEAD:main"],work,env)
def flask_repo(work):
    shutil.copy2(APP/"app.py",work/"app.py")
    shutil.copy2(APP/"requirements.txt",work/"requirements.txt")
    shutil.copytree(APP/"templates",work/"templates")
    shutil.copytree(APP/"static",work/"static")
    shutil.copytree(APP/"tickets",work/"tickets")
    (work/"README.md").write_text("# Titanic Flask Application\n\nPassenger booking application. Each reservation is saved as a JSON ticket.\n",encoding="utf-8")
def docker_repo(work):
    shutil.copytree(CONFIG,work,dirs_exist_ok=True)
    (work/"README.md").write_text("# Titanic Development Services\n\nGitea and database compose configuration. The MySQL compose file is retained as repository configuration; the target does not expose a MySQL listener. The backup directory contains deployment metadata for the booking reconciliation export.\n",encoding="utf-8")
def ops_runbook(work):
    (work/"runbooks").mkdir(parents=True)
    flag=Path("/opt/titanic/flags/gitea.txt").read_text(encoding="utf-8").strip()
    (work/"README.md").write_text("# Operations Runbook\n\nRestricted incident-response notes for the engineering team.\n",encoding="utf-8")
    (work/"runbooks"/"incident-response.md").write_text(
        "# Incident Response\n\nQuarterly recovery validation for the developer team.\n\nRecovery reference: "+flag+"\n",
        encoding="utf-8",
    )
def main():
    push("flask-app","Titanic Ocean Lines booking application",flask_repo)
    push("docker-config","Development service and container configuration",docker_repo)
    push("ops-runbook","Private engineering incident-response runbook",ops_runbook,private=True)
    print("[titanic] Gitea account, two public repositories and one private operations repository are ready")
if __name__=="__main__": main()
