FROM nginx/nginx-unprivileged:1.30.6-alpine-slim@sha256:4a898b57d7f39d38fbb4bcca315805a8192719f8538de662e3aff108041d3c82
LABEL org.opencontainers.image.source="https://github.com/rtio/rapadura-design"
COPY nginx.conf /etc/nginx/nginx.conf
COPY public/ /srv/public/
USER 101:101
ENTRYPOINT ["nginx"]
CMD ["-g", "daemon off;"]
