FROM node:20-alpine

WORKDIR /app
COPY package.json package-lock.json tsconfig.json ./
RUN npm ci
COPY src ./src
EXPOSE 8080
CMD ["npm", "run", "dev"]
