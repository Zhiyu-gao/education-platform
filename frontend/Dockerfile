FROM docker.m.daocloud.io/library/node:20-alpine AS build
WORKDIR /src
COPY package*.json ./
RUN npm ci --registry=https://registry.npmmirror.com
COPY . .
RUN npm run build:prod

FROM docker.m.daocloud.io/library/nginx:alpine
COPY --from=build /src/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
