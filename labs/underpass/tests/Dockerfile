# Ephemeral CI-only network client; never published as a target image.
FROM alpine:3.21
RUN apk add --no-cache openssh-client sshpass
COPY check_ssh.sh /usr/local/bin/check_ssh
RUN chmod 0755 /usr/local/bin/check_ssh
ENTRYPOINT ["/usr/local/bin/check_ssh"]
