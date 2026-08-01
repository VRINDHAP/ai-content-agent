FROM node:20-alpine AS base

WORKDIR /app

# Install dependencies
COPY package.json package-lock.json* ./
RUN npm install

# Copy application source code
COPY . .

# Build application
RUN npm run build

# Production image
EXPOSE 3000

ENV NODE_ENV=production

CMD ["npm", "start"]
