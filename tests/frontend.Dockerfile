FROM node:20

WORKDIR /app

# Next.js incorpora o endereço público da API no JavaScript durante o build.
ENV BACKEND_URL=http://backend:5000 \
    NEXT_PUBLIC_API_URL=http://localhost:15000 \
    NEXT_TELEMETRY_DISABLED=1

COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build && \
    cp -a public .next/standalone/public && \
    cp -a .next/static .next/standalone/.next/static && \
    mkdir -p .next/standalone/public/library && \
    chown -R 1001:1001 .next/standalone

ENV HOSTNAME=0.0.0.0 NODE_ENV=production PORT=3000
WORKDIR /app/.next/standalone
USER 1001:1001
CMD ["node", "server.js"]
