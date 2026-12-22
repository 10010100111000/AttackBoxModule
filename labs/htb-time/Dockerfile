FROM maven:3.8.8-eclipse-temurin-8 AS java-deps
WORKDIR /build
COPY java/pom.xml ./pom.xml
RUN mvn -B -ntp dependency:copy-dependencies -DincludeScope=runtime -DoutputDirectory=target/dependency

FROM ubuntu:20.04

ENV DEBIAN_FRONTEND=noninteractive
ENV JAVA_HOME=/usr/lib/jvm/java-8-openjdk-amd64

RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      apache2 libapache2-mod-php php-cli php-json \
      openjdk-8-jdk-headless openssh-server \
      curl ca-certificates \
 && rm -rf /var/lib/apt/lists/* /var/cache/apt/archives/* \
 && install -d -m 0755 /run/sshd /run/apache2 /opt/json_project/classpath /opt/jruby \
 && rm -f /etc/machine-id \
 && touch /etc/machine-id

RUN groupadd --gid 1000 pericles \
 && useradd --uid 1000 --gid 1000 --create-home --home-dir /home/pericles --shell /bin/bash pericles \
 && install -d -o pericles -g pericles -m 0700 /home/pericles/.ssh

COPY --from=java-deps /build/target/dependency/ /opt/json_project/classpath/
RUN set -eux; \
    mv /opt/json_project/classpath/jruby-complete-9.2.13.0.jar /opt/jruby/jruby-complete.jar; \
    test -s /opt/json_project/classpath/jackson-databind-2.9.8.jar; \
    test -s /opt/json_project/classpath/jackson-core-2.9.8.jar; \
    test -s /opt/json_project/classpath/jackson-annotations-2.9.8.jar; \
    test -s /opt/json_project/classpath/logback-core-1.3.0-alpha5.jar; \
    test -s /opt/json_project/classpath/h2-1.4.199.jar

COPY app/ /var/www/html/
COPY jruby/parse.rb /opt/json_project/parse.rb
COPY jruby/jruby /usr/bin/jruby
COPY config/apache-time.conf /etc/apache2/sites-available/000-default.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY scripts/start-time.sh /usr/local/bin/start-time.sh
COPY flags/user.txt /home/pericles/user.txt

RUN set -eux; \
    chmod 0755 /usr/bin/jruby /usr/local/bin/start-time.sh; \
    ssh-keygen -A; \
    sed -i 's/^export APACHE_RUN_USER=.*/export APACHE_RUN_USER=pericles/' /etc/apache2/envvars; \
    sed -i 's/^export APACHE_RUN_GROUP=.*/export APACHE_RUN_GROUP=pericles/' /etc/apache2/envvars; \
    a2enmod headers rewrite; \
    chown -R pericles:pericles /var/www/html; \
    find /var/www/html -type d -exec chmod 0555 {} +; \
    find /var/www/html -type f -exec chmod 0444 {} +; \
    chown pericles:pericles /home/pericles/user.txt; \
    chmod 0600 /home/pericles/user.txt; \
    apache2ctl configtest; \
    php -l /var/www/html/index.php; \
    php -l /var/www/html/health.php; \
    /usr/bin/jruby --version; \
    javac -version

EXPOSE 22 80
HEALTHCHECK --interval=15s --timeout=8s --start-period=30s --retries=5 CMD bash -ec 'curl -fsS http://127.0.0.1/health.php | grep -qx ok && pgrep -x sshd >/dev/null'
CMD ["/usr/local/bin/start-time.sh"]
