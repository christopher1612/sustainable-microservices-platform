FROM eclipse-temurin:8-jre
WORKDIR /usr/src/app
COPY app.jar ./app.jar
EXPOSE 80
ENTRYPOINT ["sh", "-c", "exec java $JAVA_OPTS -jar ./app.jar --port=80"]
