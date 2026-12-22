FROM ubuntu:22.04

ARG DEBIAN_FRONTEND=noninteractive
ARG RUBY_VERSION=3.3.5
ARG NODE_VERSION=16.20.2
ARG CONSUL_VERSION=1.19.2
ARG LIMESURVEY_COMMIT=4faf63d241df6dde078d5d43f0bf4c077e85f551

ENV LANG=C.UTF-8 LC_ALL=C.UTF-8 TZ=UTC RAILS_ENV=production RAILS_LOG_TO_STDOUT=true

RUN apt-get update && apt-get install -y --no-install-recommends \
    apache2 libapache2-mod-php8.1 nginx supervisor openssh-server \
    postgresql postgresql-client \
    php8.1-cli php8.1-common php8.1-curl php8.1-gd php8.1-intl \
    php8.1-mbstring php8.1-pgsql php8.1-sqlite3 php8.1-xml php8.1-zip \
    php8.1-bcmath php8.1-opcache php8.1-ldap \
    wkhtmltopdf fonts-liberation curl ca-certificates unzip xz-utils jq \
    sqlite3 zip build-essential autoconf bison libssl-dev libyaml-dev \
    libreadline-dev zlib1g-dev libffi-dev libgdbm-dev libncurses-dev libgmp-dev \
    libsqlite3-dev libxml2-dev libxslt1-dev libcurl4-openssl-dev libzip-dev \
    libicu-dev libonig-dev libjpeg-dev libpng-dev libfreetype6-dev libpq-dev python3 rsyslog \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://cache.ruby-lang.org/pub/ruby/3.3/ruby-$RUBY_VERSION.tar.gz -o /tmp/ruby.tar.gz \
    && mkdir -p /tmp/ruby-src \
    && tar -xzf /tmp/ruby.tar.gz --strip-components=1 -C /tmp/ruby-src \
    && cd /tmp/ruby-src \
    && ./configure --disable-install-doc --with-openssl-dir=/usr \
    && make -j2 && make install \
    && gem install bundler -v 2.5.18 --no-document \
    && rm -rf /tmp/ruby-src /tmp/ruby.tar.gz

RUN curl -fsSL https://nodejs.org/dist/v$NODE_VERSION/SHASUMS256.txt -o /tmp/node-shasums.txt \
    && curl -fsSL https://nodejs.org/dist/v$NODE_VERSION/node-v$NODE_VERSION-linux-x64.tar.xz -o /tmp/node.tar.xz \
    && expected="$(awk -v file="node-v$NODE_VERSION-linux-x64.tar.xz" '$2 == file {print $1}' /tmp/node-shasums.txt)" \
    && test -n "$expected" \
    && echo "$expected  /tmp/node.tar.xz" | sha256sum -c - \
    && tar -xJf /tmp/node.tar.xz -C /usr/local --strip-components=1 \
    && rm -f /tmp/node.tar.xz /tmp/node-shasums.txt

RUN curl -fsSL https://releases.hashicorp.com/consul/$CONSUL_VERSION/consul_${CONSUL_VERSION}_linux_amd64.zip -o /tmp/consul.zip \
    && echo "9315d95b19cf851f8fb0013b583ede6f61d591a9024a7dbb9b37eee45270abd2  /tmp/consul.zip" | sha256sum -c - \
    && unzip -q /tmp/consul.zip -d /usr/local/bin \
    && chmod 0755 /usr/local/bin/consul && rm -f /tmp/consul.zip

RUN mkdir -p /var/www/limesurvey /opt/heal \
    && curl -fsSL https://codeload.github.com/LimeSurvey/LimeSurvey/tar.gz/$LIMESURVEY_COMMIT -o /tmp/limesurvey.tar.gz \
    && tar -xzf /tmp/limesurvey.tar.gz --strip-components=1 -C /var/www/limesurvey \
    && test -f /var/www/limesurvey/vendor/autoload.php \
    && cp /var/www/limesurvey/docs/demosurveys/ls205_sample_survey_english.lss /opt/heal/sample-survey.lss \
    && rm -rf /var/www/limesurvey/docs /var/www/limesurvey/tests /var/www/limesurvey/.github \
    && rm -f /tmp/limesurvey.tar.gz

RUN useradd --create-home --shell /bin/bash ralph \
    && useradd --create-home --shell /bin/bash ron \
    && mkdir -p /home/ralph/resume-builder/private/exports /home/ralph/resume-builder/storage \
       /home/ralph/resume-builder-frontend /var/lib/consul /var/lib/ttp/heal \
       /var/log/heal /etc/consul.d /var/run/sshd

COPY api/Gemfile /home/ralph/resume-builder/Gemfile
COPY api/Gemfile.lock /home/ralph/resume-builder/Gemfile.lock
RUN chown -R ralph:ralph /home/ralph/resume-builder \
    && runuser -u ralph -- bash -lc 'cd /home/ralph/resume-builder && bundle config set deployment true && bundle install --jobs 2 --retry 3'

COPY api/ /home/ralph/resume-builder/
COPY frontend/package.json /home/ralph/resume-builder-frontend/package.json
COPY frontend/package-lock.json /home/ralph/resume-builder-frontend/package-lock.json
COPY frontend/src/ /home/ralph/resume-builder-frontend/src/
COPY frontend/public/ /home/ralph/resume-builder-frontend/public/
RUN chown -R ralph:ralph /home/ralph/resume-builder /home/ralph/resume-builder-frontend \
    && runuser -u ralph -- bash -lc 'cd /home/ralph/resume-builder-frontend && npm ci --no-audit --no-fund --legacy-peer-deps' \
    && runuser -u ralph -- bash -lc 'cd /home/ralph/resume-builder && bundle exec ruby scripts/create_credentials.rb'

COPY config/limesurvey.php /var/www/limesurvey/application/config/config.php
COPY config/apache-heal.conf /etc/apache2/sites-available/heal.conf
COPY config/nginx.conf /etc/nginx/sites-available/default
COPY config/consul.hcl /etc/consul.d/heal.hcl
COPY config/supervisord.conf /etc/supervisor/conf.d/heal.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY scripts/entrypoint.sh /usr/local/bin/heal-entrypoint
COPY scripts/healthcheck.sh /usr/local/bin/heal-healthcheck
COPY scripts/HealSeedSurveyCommand.php /var/www/limesurvey/application/commands/HealSeedSurveyCommand.php
COPY flags/ /opt/heal/flags/

RUN printf 'ron:AdmiDi0_pA$$w0rd\n' | chpasswd \
    && install -o root -g root -m 0600 /opt/heal/flags/root.txt /root/root.txt \
    && install -o ron -g ron -m 0600 /opt/heal/flags/user.txt /home/ron/user.txt \
    && install -o www-data -g www-data -m 0640 /opt/heal/flags/web.txt /var/lib/ttp/heal/web.txt \
    && mkdir -p /var/www/limesurvey/application/runtime /var/www/limesurvey/upload/plugins \
    && chown -R www-data:www-data /var/www/limesurvey/upload \
    && sed -i 's/^Listen 80$/Listen 8080/' /etc/apache2/ports.conf \
    && a2enmod rewrite headers && a2dissite 000-default && a2ensite heal \
    && chown -R root:www-data /var/www/limesurvey \
    && find /var/www/limesurvey -type d -exec chmod 0750 {} + \
    && find /var/www/limesurvey -type f -exec chmod 0640 {} + \
    && chown -R www-data:www-data /var/www/limesurvey/application/config \
       /var/www/limesurvey/application/runtime /var/www/limesurvey/assets \
       /var/www/limesurvey/tmp /var/www/limesurvey/upload \
    && chmod -R u+rwX,g+rwX /var/www/limesurvey/application/config \
       /var/www/limesurvey/application/runtime /var/www/limesurvey/assets \
       /var/www/limesurvey/tmp /var/www/limesurvey/upload \
    && chmod 0700 /opt/heal/flags \
    && chmod 0600 /opt/heal/flags/*.txt /opt/heal/flags/releases/*.json \
    && chmod 0755 /usr/local/bin/heal-entrypoint /usr/local/bin/heal-healthcheck \
    && chmod 0644 /etc/ssh/sshd_config /etc/consul.d/heal.hcl \
    && chown -R ralph:ralph /home/ralph \
    && rm -rf /var/lib/apt/lists/*

EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=8s --start-period=180s --retries=6 CMD ["/usr/local/bin/heal-healthcheck"]
ENTRYPOINT ["/usr/local/bin/heal-entrypoint"]
