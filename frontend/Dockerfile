FROM node:20-alpine AS builder
WORKDIR /app
ENV CI=true

# 1) deps
COPY package.json package-lock.json* ./
RUN npm ci --no-audit --no-fund

# 2) код + env (важно: .env.production попадёт в образ)
COPY . .

# 3) билд
RUN npm run build

# ---- runtime ----
FROM nginx:alpine AS runner
# Nginx слушает 3000 и проксит /api на сервис backend в docker-compose
COPY nginx.conf /etc/nginx/nginx.conf
COPY --from=builder /app/dist /usr/share/nginx/html
EXPOSE 3000
CMD ["nginx", "-g", "daemon off;"]
