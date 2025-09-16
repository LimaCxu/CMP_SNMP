FROM nginx:alpine as production

RUN mkdir -p /var/www/cloud && sed -i 's/dl-cdn.alpinelinux.org/mirrors.aliyun.com/g' /etc/apk/repositories
RUN rm -fr /etc/nginx/conf.d/default.conf

WORKDIR /var/www/

COPY docker/nginx_ops.conf  /etc/nginx/conf.d/cloud_frontend.conf

#RUN wget https://gitee.com//blue_chubby/codo/raw/c-codo/codo.tar.gz && tar zxf codo.tar.gz && rm -fr codo.tar.gz

ADD ./releases/codo.tar.gz .


EXPOSE 80
EXPOSE 443

STOPSIGNAL SIGTERM

CMD ["nginx", "-g", "daemon off;"]