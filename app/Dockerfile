# Development stage
FROM node:20-alpine AS development
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
EXPOSE 4200
CMD ["npm", "start"]

# Builder stage for production
FROM node:20-alpine AS builder
ARG APP_ENV=dev
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build:${APP_ENV}

# Production stage
FROM nginx:alpine AS production
RUN apk add --no-cache openssl \
  && mkdir -p /etc/nginx/certs \
  && openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
    -subj "/C=US/ST=NA/L=NA/O=SelfSigned/OU=Dev/CN=localhost" \
    -keyout /etc/nginx/certs/selfsigned.key \
    -out /etc/nginx/certs/selfsigned.crt

COPY nginx/default.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist/evexia/browser /usr/share/nginx/html
RUN if [ -f /usr/share/nginx/html/index.csr.html ]; then \
      mv /usr/share/nginx/html/index.csr.html /usr/share/nginx/html/index.html; \
    fi

EXPOSE 443
