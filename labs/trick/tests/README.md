# Trick acceptance test

Dockerfile.attacker builds a small independent learner container. acceptance.py performs the public attack path over DNS, HTTP and SSH; it does not inspect target files through Docker or use the Worker.

The target is reachable as trick-target on the isolated CI bridge. The attacker sends DNS queries to the target IP and uses explicit HTTP Host headers for trick.test, preprod-payroll.trick.test and preprod-marketing.trick.test. This keeps the test independent of the attacker's /etc/hosts file while exercising the same BIND and Nginx virtual-host behavior a learner discovers manually.
\n