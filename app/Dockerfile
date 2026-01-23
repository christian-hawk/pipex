FROM node:20-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
RUN apk add --no-cache openssl \
  && mkdir -p /etc/nginx/certs \
  && openssl req -x509 -nodes -newkey rsa:2048 -days 365 \
    -subj "/C=US/ST=NA/L=NA/O=SelfSigned/OU=Dev/CN=localhost" \
    -keyout /etc/nginx/certs/selfsigned.key \
    -out /etc/nginx/certs/selfsigned.crt

COPY nginx/default.conf /etc/nginx/conf.d/default.conf
COPY --from=builder /app/dist/evexia/browser /usr/share/nginx/html

EXPOSE 443
