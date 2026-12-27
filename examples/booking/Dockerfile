FROM eclipse-temurin:17-jdk-noble AS sdk
WORKDIR /sdk
COPY --from=guardian-java-sdk / ./
RUN --mount=type=cache,id=guardian-example-gradle,sharing=locked,target=/root/.gradle ./gradlew --no-daemon --quiet publishToMavenLocal

FROM eclipse-temurin:17-jdk-noble AS build
WORKDIR /example
COPY --from=sdk /root/.m2/repository/io/github/prottay-ray /root/.m2/repository/io/github/prottay-ray
COPY . .
RUN --mount=type=cache,id=guardian-example-gradle,sharing=locked,target=/root/.gradle ./gradlew --no-daemon --quiet bootJar

# Only built with --target tests, which test.sh does.
FROM build AS tests
RUN --mount=type=cache,id=guardian-example-gradle,sharing=locked,target=/root/.gradle ./gradlew --no-daemon test

FROM eclipse-temurin:17-jre-noble
COPY --from=build /example/*-service/build/libs/*.jar /
USER 10001
ENTRYPOINT ["java", "-jar"]
