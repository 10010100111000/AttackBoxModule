FROM node:22.16.0-bookworm-slim

ENV NODE_ENV=production \
    PORT=8080 \
    DATA_DIR=/var/lib/campus-orientation \
    SMS_TRANSPORT=lab-inbox

WORKDIR /app
COPY package.json ./
RUN npm install --omit=dev --no-audit --no-fund \
    && npm cache clean --force
COPY server.js ./
COPY src ./src
COPY public ./public

RUN mkdir -p /var/lib/campus-orientation \
    && chown -R node:node /app /var/lib/campus-orientation
USER node

EXPOSE 8080
VOLUME ["/var/lib/campus-orientation"]
HEALTHCHECK --interval=20s --timeout=3s --start-period=8s --retries=3 \
  CMD node -e "fetch('http://127.0.0.1:8080/health').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"
CMD ["node", "--experimental-sqlite", "server.js"]
