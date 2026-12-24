FROM docker.m.daocloud.io/library/maven:3-eclipse-temurin-8 AS build
WORKDIR /src
COPY settings.xml /root/.m2/settings.xml
COPY . .
RUN mvn -B -DskipTests -Dmaven.test.skip=true package

FROM docker.m.daocloud.io/library/eclipse-temurin:8-jre
WORKDIR /app
COPY --from=build /src/ruoyi-admin/target/ruoyi-admin.jar /app/app.jar
ENV JAVA_OPTS="-Xms256m -Xmx768m -Dfile.encoding=UTF-8"
EXPOSE 8080
ENTRYPOINT ["sh","-c","java $JAVA_OPTS -jar /app/app.jar"]
