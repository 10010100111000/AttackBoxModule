from __future__ import annotations
import os, subprocess, requests
TARGET=os.environ.get("TARGET_URL","http://titanic-target")
HOST=os.environ.get("TARGET_HOST","titanic-target")
EXPECTED=os.environ["EXPECTED_USER_FLAG"]
OPTS=["-o","StrictHostKeyChecking=no","-o","UserKnownHostsFile=/dev/null","-o","LogLevel=ERROR","-o","ConnectTimeout=5","-o","PreferredAuthentications=password","-o","PubkeyAuthentication=no"]
def main():
    assert requests.get(TARGET+"/",headers={"Host":"titanic.htb"},timeout=10).status_code==200
    assert requests.get(TARGET+"/developer/flask-app",headers={"Host":"dev.titanic.htb"},allow_redirects=False,timeout=10).status_code==200
    result=subprocess.run(["sshpass","-p","25282528","ssh",*OPTS,f"developer@{HOST}","cat /home/developer/user.txt"],capture_output=True,text=True,timeout=15,check=True)
    assert result.stdout.strip()==EXPECTED
    print("PASS: booking portal, Gitea repository and SSH User Flag survive target restart")
if __name__=="__main__": main()
