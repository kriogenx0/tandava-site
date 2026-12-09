FROM nginx:1.27-alpine

COPY deploy/nginx-main.conf /etc/nginx/nginx.conf
COPY deploy/nginx.conf /etc/nginx/conf.d/default.conf
# Newsletter signup handler and the DNS resolver it needs (deploy/subscribe.js).
COPY deploy/subscribe.js /etc/nginx/njs/subscribe.js
COPY deploy/resolver.conf.template /etc/nginx/templates/resolver.conf.template
ENV NGINX_ENTRYPOINT_LOCAL_RESOLVERS=1

COPY index.html privacy.html 404.html robots.txt llms.txt sitemap.xml manifest.json /usr/share/nginx/html/
# Browsers and crawlers ask for /favicon.ico at the root.
COPY assets/favicon.ico /usr/share/nginx/html/
COPY css /usr/share/nginx/html/css
COPY js /usr/share/nginx/html/js
COPY assets /usr/share/nginx/html/assets

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget -q -O /dev/null http://127.0.0.1/ || exit 1
