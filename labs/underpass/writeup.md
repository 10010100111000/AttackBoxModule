# Underpass — instructor notes

1. Enumerate UDP 161 with SNMPv2c public, in addition to TCP 22/80.
2. Investigate native daloRADIUS operator login at /daloradius/app/operators/login.php.
3. Original operator credentials: administrator / radius. Enumerate real radcheck MD5 hash for svcMosh: 412DD4759978ACFCC81DEAB01B382403.
4. Recover weak password offline (underwaterfriends), authenticate through real SSH and read /home/svcMosh/user.txt.
5. Inspect sudo -l, run sudo /usr/bin/mosh-server new -p 60002 and use actual mosh-client with its MOSH_KEY to connect over UDP; root.txt is readable only in root context.

Reference: https://0xdf.gitlab.io/2025/05/10/htb-underpass.html
