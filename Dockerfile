# MIRRA — bitta konteyner: Vite build + Node server (SQLite)
FROM node:22-slim AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run setup && npm run build

FROM node:22-slim
WORKDIR /app
ENV NODE_ENV=production PORT=8787 DB_PATH=/data/mirra.db UPLOADS_DIR=/data/uploads VAPID_FILE=/data/vapid.json
COPY package*.json ./
RUN npm ci --omit=dev
COPY server ./server
COPY scripts/check-node.mjs scripts/backup.mjs ./scripts/
COPY --from=build /app/dist ./dist
VOLUME /data
EXPOSE 8787
CMD ["node", "--disable-warning=ExperimentalWarning", "server/index.js"]
