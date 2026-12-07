# syntax=docker/dockerfile:1.7
ARG PAC4J_VERSION=6.0.3
FROM maven:3.9.9-eclipse-temurin-17-alpine AS build
ARG PAC4J_VERSION
WORKDIR /build
COPY pom.xml .
RUN mvn -B -ntp -Dpac4j.version=${PAC4J_VERSION} dependency:go-offline
COPY src/ src/
RUN mvn -B -ntp -DskipTests -Dpac4j.version=${PAC4J_VERSION} package \
 && test -s target/principal.jar

FROM eclipse-temurin:17-jre-alpine AS runtime
ARG PAC4J_VERSION=6.0.3
RUN apk add --no-cache curl \
 && addgroup -S -g 10001 principal \
 && adduser -S -D -H -u 10001 -G principal -s /sbin/nologin principal \
 && mkdir -p /opt/principal/flags /var/lib/principal \
 && chown principal:principal /opt/principal/flags \
 && chmod 0700 /opt/principal/flags \
 && chown -R principal:principal /var/lib/principal \
 && chmod 0750 /var/lib/principal
WORKDIR /opt/principal
COPY --from=build /build/target/principal.jar /opt/principal/app.jar
COPY flags/web.txt /opt/principal/flags/web.txt
RUN chown root:root /opt/principal/app.jar \
 && chown root:principal /opt/principal/flags/web.txt \
 && chmod 0444 /opt/principal/app.jar \
 && chmod 0440 /opt/principal/flags/web.txt
ENV PAC4J_VERSION=${PAC4J_VERSION}
ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=65 -XX:+ExitOnOutOfMemoryError"
EXPOSE 8080
HEALTHCHECK --interval=20s --timeout=5s --start-period=45s --retries=3 \
  CMD ["sh","-c","curl -fsS http://127.0.0.1:8080/health | grep -Fxq ok"]
USER 10001:10001
ENTRYPOINT ["java","-jar","/opt/principal/app.jar"]
