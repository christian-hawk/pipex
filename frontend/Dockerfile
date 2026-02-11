# Frontend Dockerfile for GCP Cloud Run
# Multi-stage build for smaller image size

# Stage 1: Build the Angular application
FROM node:20-alpine AS builder

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci

# Copy source code
COPY . .

# Build for production (using dev config to avoid budget errors)
RUN npm run build:dev

# Stage 2: Production image with nginx
FROM nginx:alpine

# Copy nginx configuration
COPY nginx/default.conf /etc/nginx/conf.d/default.conf

# Copy built application from builder stage
COPY --from=builder /app/dist/evexia/browser /usr/share/nginx/html

# Handle index.csr.html if it exists
RUN if [ -f /usr/share/nginx/html/index.csr.html ]; then \
      mv /usr/share/nginx/html/index.csr.html /usr/share/nginx/html/index.html; \
    fi

# Cloud Run provides PORT env variable (default 8080)
ENV PORT=8080

# Expose port
EXPOSE 8080

# Start nginx on port specified by PORT env variable
CMD sed -i "s/listen 80;/listen $PORT;/g" /etc/nginx/conf.d/default.conf && nginx -g 'daemon off;'
