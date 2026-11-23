FROM maven:3.8.8-eclipse-temurin-8 AS build
WORKDIR /src
COPY orders-src /src
RUN mvn -q -DskipTests package \
 && test -f /src/target/orders.jar \
 && cp /src/target/orders.jar /src/app.jar

FROM eclipse-temurin:8-jre
WORKDIR /usr/src/app
COPY --from=build /src/app.jar ./app.jar
EXPOSE 8080
ENTRYPOINT ["sh", "-c", "exec java $JAVA_OPTS -jar ./app.jar --port=8080"]
