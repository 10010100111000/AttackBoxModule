# syntax=docker/dockerfile:1.7
FROM maven:3.9.9-eclipse-temurin-11-alpine AS build
WORKDIR /build
COPY pom.xml .
RUN mvn -B -ntp dependency:go-offline
COPY src/ src/
RUN mvn -B -ntp -DskipTests package && test -s target/spring-webapp.jar

FROM eclipse-temurin:11-jre-alpine AS runtime
RUN apk add --no-cache curl su-exec \
 && addgroup -S -g 1000 frank \
 && adduser -S -D -H -u 1000 -G frank -s /bin/sh frank \
 && mkdir -p /var/www/WebApp/src/main/uploads /opt/inject/flags \
 && chown frank:frank /var/www/WebApp/src/main/uploads \
 && chmod 0755 /var/www/WebApp/src/main/uploads

WORKDIR /var/www/WebApp
COPY --from=build /build/target/spring-webapp.jar /opt/inject/app.jar
COPY pom.xml /var/www/WebApp/pom.xml
COPY src/main/ /var/www/WebApp/src/main/
COPY flags/user.txt /opt/inject/flags/web.txt
COPY scripts/entrypoint.sh /usr/local/bin/inject-entrypoint

RUN chown root:root /opt/inject/app.jar /var/www/WebApp/pom.xml \
 && chmod 0444 /opt/inject/app.jar /var/www/WebApp/pom.xml \
 && chown -R root:root /var/www/WebApp/src/main \
 && chown -R frank:frank /var/www/WebApp/src/main/uploads \
 && chmod 0755 /usr/local/bin/inject-entrypoint \
 && chown frank:frank /opt/inject/flags /opt/inject/flags/web.txt \
 && chmod 0700 /opt/inject/flags \
 && chmod 0400 /opt/inject/flags/web.txt

EXPOSE 8080
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=3 CMD ["sh","-c","curl -fsS http://127.0.0.1:8080/health | grep -Fxq ok"]
ENTRYPOINT ["/usr/local/bin/inject-entrypoint"]
