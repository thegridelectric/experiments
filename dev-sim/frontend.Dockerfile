# syntax=docker/dockerfile:1
#
# The web frontend from a gridworks-web-frontend checkout, which is the
# build context. The image holds the app and its toolchain. The pod
# builds the production bundle (so the page uses the host that served
# it) and serves it with `vite preview`.
#
#     podman build -t localhost/beech-sim_frontend:latest -f frontend.Dockerfile \
#         --ignorefile frontend.Dockerfile.dockerignore \
#         .sources/gridworks-web-frontend

FROM node:22-bookworm-slim
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
EXPOSE 5173
CMD ["sh", "-c", "npx vite build && exec npx vite preview --host 0.0.0.0 --port 5173 --strictPort"]
