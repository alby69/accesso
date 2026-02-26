# server/Dockerfile
FROM node:22-slim

RUN apt-get update && apt-get install -y openssl sqlite3 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY package*.json ./
RUN npm install

COPY prisma ./prisma/
RUN npx prisma generate

COPY . .

# Environment variables
ENV PORT=3001
ENV DATABASE_URL=file:/app/prisma/dev.db

EXPOSE 3001

CMD ["npm", "start"]
