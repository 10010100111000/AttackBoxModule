#!/bin/sh
export JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64
export CATALINA_OPTS="${CATALINA_OPTS:-} -Djava.awt.headless=true -Djava.io.tmpdir=/var/lib/tomcat9/temp -Dstrutted.data.dir=/var/lib/strutted/data"
