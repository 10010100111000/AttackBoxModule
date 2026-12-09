FROM ruby:3.3.7-bookworm AS build

ARG CAMAELEON_COMMIT=c3292fef7a84543a65584cab654a39b25bc7f523
ARG MINIO_RELEASE=RELEASE.2025-09-07T16-13-09Z
ARG MC_RELEASE=RELEASE.2025-08-13T08-35-41Z

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential git curl ca-certificates pkg-config \
    libsqlite3-dev libyaml-dev libffi-dev libxml2-dev libxslt1-dev \
    zlib1g-dev libssl-dev libpam0g-dev libedit-dev \
 && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/openssh-9.9p1.tar.gz -o /tmp/openssh.tar.gz \
 && actual="$(openssl dgst -sha256 -binary /tmp/openssh.tar.gz | base64 -w0)" \
 && test "$actual" = "s0P7zb/4fxWxmG5uFdbU/Jp9NgZr5rf7UHCHuo+WbAI=" \
 && mkdir /tmp/openssh && tar -xzf /tmp/openssh.tar.gz -C /tmp/openssh --strip-components=1 \
 && cd /tmp/openssh \
 && ./configure --prefix=/usr --sysconfdir=/etc/ssh --with-pam --with-privsep-path=/run/sshd --with-privsep-user=sshd \
 && make -j2 && make install \
 && rm -rf /tmp/openssh /tmp/openssh.tar.gz

RUN set -eu; \
    minio_url="https://github.com/minio/minio/releases/download/${MINIO_RELEASE}/minio.linux-amd64.${MINIO_RELEASE}"; \
    mc_url="https://github.com/minio/mc/releases/download/${MC_RELEASE}/mc.linux-amd64.${MC_RELEASE}"; \
    curl -fsSL "$minio_url" -o /usr/local/bin/minio; \
    curl -fsSL "$minio_url.sha256sum" -o /tmp/minio.sha256sum; \
    expected="$(awk '{print $1}' /tmp/minio.sha256sum)"; \
    actual="$(sha256sum /usr/local/bin/minio | awk '{print $1}')"; \
    test "$expected" = "$actual"; \
    curl -fsSL "$mc_url" -o /usr/local/bin/mc; \
    curl -fsSL "$mc_url.sha256sum" -o /tmp/mc.sha256sum; \
    expected="$(awk '{print $1}' /tmp/mc.sha256sum)"; \
    actual="$(sha256sum /usr/local/bin/mc | awk '{print $1}')"; \
    test "$expected" = "$actual"; \
    chmod 0755 /usr/local/bin/minio /usr/local/bin/mc; \
    rm -f /tmp/minio.sha256sum /tmp/mc.sha256sum

RUN git clone https://github.com/owen2345/camaleon-cms.git /opt/camaleon-cms \
 && cd /opt/camaleon-cms \
 && git checkout "$CAMAELEON_COMMIT" \
 && test "$(ruby -e "require './lib/camaleon_cms/version'; print CamaleonCms::VERSION")" = "2.9.0"

RUN gem install rails -v 8.0.1 --no-document \
 && rails _8.0.1_ new /opt/factsapp --database=sqlite3 \
      --skip-javascript --skip-hotwire --skip-action-mailbox \
      --skip-action-text --skip-active-storage --skip-test --skip-system-test \
      --skip-bundle --force \
 && sed -i 's/config.assume_ssl = true/config.assume_ssl = false/' /opt/factsapp/config/environments/production.rb \
 && sed -i 's/config.force_ssl = true/config.force_ssl = false/' /opt/factsapp/config/environments/production.rb

WORKDIR /opt/factsapp
COPY config/manifest.js /opt/factsapp/app/assets/config/manifest.js
COPY scripts/strip-json-comments.rb /tmp/strip-json-comments.rb

RUN sed -i '/gem "propshaft"/d' Gemfile \
 && sed -i 's/gem "rails", "~> 8.0.1"/gem "rails", "8.0.1"/' Gemfile \
 && printf '\n# Pinned vulnerable CMS source for the Facts training target.\ngem "camaleon_cms", path: "/opt/camaleon-cms"\ngem "non-digest-assets", "2.5.0"\ngem "sprockets-rails", ">= 3.5.2"\n' >> Gemfile \
 && echo 'gem "oj"' >> Gemfile \
 && echo 'gem "json", "< 3"' >> Gemfile \
 && echo 'gem "cama_contact_form", "0.1.0"' >> Gemfile \
 && echo 'gem "cama_meta_tag", "1.7.2"' >> Gemfile \
 && bundle config set path vendor/bundle \
 && bundle install \
 && ruby /tmp/strip-json-comments.rb $(find vendor/bundle -type f -path '*/config/camaleon_plugin.json' -print) $(find /opt/camaleon-cms/app/apps -type f -name '*.json' -print) /opt/camaleon-cms/config/system.json \
 && bundle exec rails generate camaleon_cms:install \
 && bundle install

COPY config/system.json /opt/factsapp/config/system.json
COPY config/initializers/facts_lab.rb /opt/factsapp/config/initializers/facts_lab.rb
COPY config/database.yml /opt/factsapp/config/database.yml
COPY scripts/bootstrap-cms.rb /opt/factsapp/scripts/bootstrap-cms.rb

RUN bundle exec rake camaleon_cms:generate_migrations \
 && mkdir -p /opt/facts-seed \
 && ssh-keygen -q -t ed25519 -a 64 -N "dragonballz" -C "trivia@facts.trytopwn.test" -f /opt/facts-seed/id_ed25519 \
 && chmod 0600 /opt/facts-seed/id_ed25519

FROM nginx:1.26.3-bookworm AS nginx

FROM ruby:3.3.7-bookworm AS runtime
ENV RAILS_ENV=production \
    RACK_ENV=production \
    BUNDLE_WITHOUT=development:test \
    BUNDLE_PATH=/opt/factsapp/vendor/bundle \
    HOME=/root

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl tini sudo util-linux passwd procps \
    libsqlite3-0 libyaml-0-2 libffi8 libxml2 libxslt1.1 libpcre2-8-0 \
    zlib1g libssl3 libpam0g libedit2 imagemagick \
 && rm -rf /var/lib/apt/lists/* \
 && groupadd --gid 1001 trivia \
 && useradd --uid 1001 --gid trivia --password 'x' --create-home --home-dir /home/trivia --shell /bin/bash trivia \
 && groupadd --gid 1002 william \
 && useradd --uid 1002 --gid william --create-home --home-dir /home/william --shell /bin/bash william \
 && groupadd --system minio \
 && useradd --system --gid minio --home-dir /var/lib/minio --create-home --shell /usr/sbin/nologin minio \
 && useradd --system --no-create-home --shell /usr/sbin/nologin sshd \
 && (getent group www-data >/dev/null || groupadd --system www-data) \
 && (id -u www-data >/dev/null 2>&1 || useradd --system --gid www-data --no-create-home --shell /usr/sbin/nologin www-data) \
 && mkdir -p /run/sshd /run/nginx /var/log/nginx /var/lib/minio /var/lib/minio-data \
      /opt/facts-seed /opt/factsapp/storage /home/trivia/.ssh /etc/sudoers.d \
      /var/cache/nginx/client_temp /var/cache/nginx/proxy_temp /var/cache/nginx/fastcgi_temp \
      /var/cache/nginx/uwsgi_temp /var/cache/nginx/scgi_temp \
 && chmod 0700 /home/trivia/.ssh

COPY --from=nginx /usr/sbin/nginx /usr/sbin/nginx
COPY --from=nginx /etc/nginx/mime.types /etc/nginx/mime.types
COPY --from=build /usr/bin/ssh /usr/bin/ssh
COPY --from=build /usr/bin/ssh-keygen /usr/bin/ssh-keygen
COPY --from=build /usr/bin/ssh-keyscan /usr/bin/ssh-keyscan
COPY --from=build /usr/bin/scp /usr/bin/scp
COPY --from=build /usr/sbin/sshd /usr/sbin/sshd
COPY --from=build /usr/libexec /usr/libexec
COPY --from=build /usr/local/bin/minio /usr/local/bin/minio
COPY --from=build /usr/local/bin/mc /usr/local/bin/mc
COPY --from=build /opt/camaleon-cms /opt/camaleon-cms
COPY --from=build /opt/factsapp /opt/factsapp
COPY --from=build /opt/facts-seed/id_ed25519 /opt/facts-seed/id_ed25519
COPY --from=build /opt/facts-seed/id_ed25519.pub /opt/facts-seed/id_ed25519.pub
COPY config/nginx.conf /etc/nginx/nginx.conf
COPY config/sshd_config /etc/ssh/sshd_config
COPY support/minio-cms-policy.json /etc/minio/facts-cms-policy.json
COPY support/logo.svg /opt/facts-seed/logo.svg
COPY support/research-notes.svg /opt/facts-seed/research-notes.svg
COPY support/claim-verification.svg /opt/facts-seed/claim-verification.svg
COPY licenses/ /usr/share/doc/ttp-facts/licenses/
COPY THIRD_PARTY_NOTICES.md /usr/share/doc/ttp-facts/THIRD_PARTY_NOTICES.md
COPY flags/cms_admin.txt /opt/facts-seed/cms_admin.txt
COPY flags/user.txt /opt/facts-seed/user.txt
COPY flags/root.txt /opt/facts-seed/root.txt
COPY scripts/entrypoint.sh /usr/local/sbin/facts-entrypoint
COPY scripts/seed-minio.sh /usr/local/sbin/facts-seed-minio

RUN gem install facter -v 4.10.0 --no-document \
      --install-dir "$(ruby -rrubygems -e 'print Gem.default_dir')" --bindir /usr/bin \
 && chmod 0755 /usr/local/sbin/facts-entrypoint /usr/local/sbin/facts-seed-minio \
 && install -o root -g trivia -m 0644 /opt/facts-seed/id_ed25519.pub /home/trivia/.ssh/authorized_keys \
 && chmod 0600 /opt/facts-seed/id_ed25519 \
 && chmod 0600 /opt/facts-seed/cms_admin.txt \
 && chown -R trivia:trivia /opt/factsapp \
 && chown -R minio:minio /var/lib/minio /var/lib/minio-data \
 && chown -R www-data:www-data /var/cache/nginx \
 && printf '%s\n' 'trivia ALL=(root) NOPASSWD: /usr/bin/facter' > /etc/sudoers.d/trivia-facter \
 && chmod 0440 /etc/sudoers.d/trivia-facter \
 && install -o root -g william -m 0644 /opt/facts-seed/user.txt /home/william/user.txt \
 && install -o root -g root -m 0600 /opt/facts-seed/root.txt /root/root.txt \
 && rm -f /opt/facts-seed/user.txt /opt/facts-seed/root.txt \
 && install -d -o root -g root -m 0700 /root/.ssh

EXPOSE 22 80 54321
HEALTHCHECK --interval=20s --timeout=5s --start-period=180s --retries=5 \
  CMD curl -fsS http://127.0.0.1/ >/dev/null && pgrep -x minio >/dev/null && pgrep -x sshd >/dev/null

ENTRYPOINT ["/usr/bin/tini", "-g", "--", "/usr/local/sbin/facts-entrypoint"]
