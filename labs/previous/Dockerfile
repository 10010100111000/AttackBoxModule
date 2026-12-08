# syntax=docker/dockerfile:1.7
FROM node:20.18.1-bookworm-slim AS web-build
# NextAuth middleware is bundled during next build; pin its canonical public URL at build time.
ENV NEXTAUTH_URL=http://previous.test
WORKDIR /src
COPY package.json ./
RUN npm install --no-audit --no-fund
COPY . .
RUN npm run build \
 && test -s .next/server/pages/api/auth/'[...nextauth].js' \
 && test -s .next/server/middleware.js \
 && test -s .next/server/pages/docs/content/examples.js

FROM golang:1.23.6-bookworm AS provider-build
WORKDIR /src/provider
COPY provider/go.mod ./
COPY provider/main.go ./
RUN go mod tidy \
 && go mod verify \
 && CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -ldflags="-s -w" -o /out/terraform-provider-examples .

FROM debian:bookworm-slim AS terraform-build
ARG TERRAFORM_VERSION=1.8.5
RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl unzip \
 && rm -rf /var/lib/apt/lists/*
RUN curl -fsSLo /tmp/terraform_${TERRAFORM_VERSION}_linux_amd64.zip "https://releases.hashicorp.com/terraform/$TERRAFORM_VERSION/terraform_${TERRAFORM_VERSION}_linux_amd64.zip" \
 && curl -fsSLo /tmp/SHA256SUMS "https://releases.hashicorp.com/terraform/$TERRAFORM_VERSION/terraform_${TERRAFORM_VERSION}_SHA256SUMS" \
 && (cd /tmp && grep "terraform_${TERRAFORM_VERSION}_linux_amd64.zip$" SHA256SUMS | sha256sum -c -) \
 && unzip -q /tmp/terraform_${TERRAFORM_VERSION}_linux_amd64.zip -d /out \
 && test -x /out/terraform

FROM node:20.18.1-bullseye-slim AS node-runtime

FROM ubuntu:22.04 AS runtime
ARG DEBIAN_FRONTEND=noninteractive
ENV DEBIAN_FRONTEND=noninteractive NODE_ENV=production
RUN apt-get update \
 && apt-get install -y --no-install-recommends nginx openssh-server sudo curl ca-certificates netcat-openbsd bash login libatomic1 libstdc++6 \
 && rm -rf /var/lib/apt/lists/* \
 && mkdir -p /run/sshd /run/nginx /opt/previous/flags /opt/examples /root/examples /usr/local/go/bin \
 && rm -f /etc/nginx/sites-enabled/default
COPY --from=node-runtime /usr/local/bin/node /usr/local/bin/node
RUN useradd --create-home --uid 1000 --shell /bin/bash jeremy \
 && echo 'jeremy:MyNameIsJeremyAndILovePancakes' | chpasswd \
 && mkdir -p /home/jeremy/.cache \
 && chown -R jeremy:jeremy /home/jeremy/.cache
WORKDIR /home/jeremy/docker/previous
COPY --from=web-build /src/.next/standalone/ ./
COPY --from=web-build /src/.next/static/ ./.next/static/
COPY --from=web-build /src/public/ ./public/
COPY --from=provider-build /out/terraform-provider-examples /usr/local/go/bin/terraform-provider-examples
COPY --from=terraform-build /out/terraform /usr/bin/terraform
COPY flags/web.txt /opt/previous/flags/web.txt
COPY flags/flag2.txt /tmp/flag2.txt
COPY flags/user.txt /home/jeremy/user.txt
COPY flags/root.txt /root/root.txt
COPY terraform/examples/ /opt/examples/
COPY config/sshd_config /etc/ssh/sshd_config
COPY config/sudoers-previous /etc/sudoers.d/previous
COPY nginx/default.conf /etc/nginx/conf.d/default.conf
COPY scripts/entrypoint.sh /usr/local/bin/previous-entrypoint
COPY public/examples/hello-world.ts /root/examples/hello-world.ts
RUN <<'EOF'
set -eux
install -m 0644 /tmp/flag2.txt .next/server/pages/api/auth/flag2.txt
rm -f /tmp/flag2.txt
mkdir -p /home/jeremy/docker/previous/public/examples
chown -R root:www-data /home/jeremy/docker/previous
chmod 0755 /home/jeremy /home/jeremy/docker /home/jeremy/docker/previous
chmod 0755 /home/jeremy/docker/previous/public /home/jeremy/docker/previous/public/examples
chown root:www-data /opt/previous/flags/web.txt
chmod 0440 /opt/previous/flags/web.txt
chown root:jeremy /home/jeremy/user.txt
chmod 0440 /home/jeremy/user.txt
chown root:root /root/root.txt
chmod 0600 /root/root.txt
chown root:root /usr/local/go/bin/terraform-provider-examples /usr/bin/terraform
chmod 0755 /usr/local/go/bin/terraform-provider-examples /usr/bin/terraform /usr/local/bin/previous-entrypoint
# Keep the original example as the initial Terraform provider source.
chown root:root /root/examples/hello-world.ts
chmod 0644 /root/examples/hello-world.ts
chown root:root /opt/examples/main.tf
chmod 0644 /opt/examples/main.tf
chmod 0440 /etc/sudoers.d/previous
visudo -cf /etc/sudoers.d/previous
mkdir -p /opt/provider-mirror/previous.test/terraform/examples/0.1.0/linux_amd64
cp /usr/local/go/bin/terraform-provider-examples /opt/provider-mirror/previous.test/terraform/examples/0.1.0/linux_amd64/terraform-provider-examples_v0.1.0
cat > /tmp/terraform-init.rc <<'TFR'
provider_installation {
  filesystem_mirror {
    path = "/opt/provider-mirror"
    include = ["previous.test/terraform/examples"]
  }
}
TFR
HOME=/home/jeremy TF_CLI_CONFIG_FILE=/tmp/terraform-init.rc /usr/bin/terraform -chdir=/opt/examples init -backend=false -input=false
rm -rf /opt/provider-mirror /tmp/terraform-init.rc
cat > /home/jeremy/.terraformrc <<'TFR'
provider_installation {
  dev_overrides {
    "previous.test/terraform/examples" = "/usr/local/go/bin"
  }
  direct {}
}
TFR
chown jeremy:jeremy /home/jeremy/.terraformrc
chmod 0664 /home/jeremy/.terraformrc
HOME=/home/jeremy /usr/bin/terraform -chdir=/opt/examples apply -auto-approve
chown -R root:root /opt/examples
nginx -t
node --version
nginx -v
/usr/sbin/sshd -t
test -s .next/server/pages/api/auth/'[...nextauth].js'
test -s .next/server/pages/api/auth/flag2.txt
test -x /usr/local/go/bin/terraform-provider-examples
test "$(stat -c %a /root/root.txt)" = 600
test "$(stat -c %a /home/jeremy/user.txt)" = 440
EOF
EXPOSE 22 80
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=3 CMD curl -fsS http://127.0.0.1/ >/dev/null && nc -z 127.0.0.1 22
ENTRYPOINT ["/usr/local/bin/previous-entrypoint"]
