FROM node:20-alpine AS build

WORKDIR /app

RUN corepack enable && corepack prepare pnpm@8.6.0 --activate

COPY . .

RUN pnpm config set packageManager "pnpm@8.6.0"
RUN pnpm install && pnpm build

FROM nginx:alpine

COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]

