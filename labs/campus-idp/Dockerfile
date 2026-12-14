FROM node:22.24.0-bookworm-slim

ENV NODE_ENV=production \
    PORT=8081 \
    DATA_DIR=/var/lib/campus-idp

WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --omit=dev --no-audit --no-fund \
    && npm cache clean --force
COPY src ./src
COPY public ./public
COPY scripts ./scripts

RUN mkdir -p /var/lib/campus-idp \
    && chown -R node:node /app /var/lib/campus-idp
USER node

EXPOSE 8081
VOLUME ["/var/lib/campus-idp"]
HEALTHCHECK --interval=20s --timeout=3s --start-period=10s --retries=3 \
  CMD node --experimental-sqlite -e "fetch('http://127.0.0.1:8081/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"

CMD ["node", "--experimental-sqlite", "src/server.js"]
