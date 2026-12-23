#!/bin/sh
set -eu
# Original interface-name filter: the deployed host exposed eth0, not enp*.
netstat -i | grep enp | tr -s ' ' | cut -d ' ' -f3,7 >> /opt/gnuplot/netdata.dat
uptime | grep -o "load average:.*$" | cut -d ' ' -f 3 | sed 's/,//g' >> /opt/gnuplot/loaddata.dat
echo "$(tail -60 /opt/gnuplot/netdata.dat)" > /opt/gnuplot/netdata.dat
echo "$(tail -60 /opt/gnuplot/loaddata.dat)" > /opt/gnuplot/loaddata.dat
