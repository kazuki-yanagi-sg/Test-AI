FROM node:20-alpine

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci || npm install

# Copy application files
COPY . .

EXPOSE 3000

# Development mode with Vite
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]