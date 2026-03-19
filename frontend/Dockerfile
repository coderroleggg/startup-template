FROM node:22-alpine

WORKDIR /app

RUN npm install -g npm@latest

COPY package.json package-lock.json* ./
RUN npm ci

COPY . .

RUN npm run build

CMD ["npm", "start"]
