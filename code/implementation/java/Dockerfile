# Implementation & Operations Java platform image (multi-stage). Build context: code/implementation
#   docker build -f java/Dockerfile -t ai-agent-platform:dev .
FROM gradle:jdk21 AS build
WORKDIR /src/java
COPY java/ ./
RUN gradle bootJar --no-daemon -q

FROM eclipse-temurin:21-jre
WORKDIR /app
COPY --from=build /src/java/build/libs/*.jar app.jar
COPY config/jurisdictions /config/jurisdiction
ENV JURISDICTION_CONFIG_DIR=/config/jurisdiction
USER 1000:1000
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75.0", "-jar", "/app/app.jar"]
