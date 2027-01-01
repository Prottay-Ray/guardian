plugins {
    java
    id("org.springframework.boot") version "3.5.16"
}

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(17)
    }
}

dependencies {
    implementation(platform("org.springframework.boot:spring-boot-dependencies:3.5.16"))
    implementation("org.springframework.boot:spring-boot-starter-web")
    // Metrics for Prometheus. Guardian adds its own when these are there.
    implementation("org.springframework.boot:spring-boot-starter-actuator")
    runtimeOnly("io.micrometer:micrometer-registry-prometheus")
    implementation("io.github.prottay-ray:guardian-spring-boot-starter:1.0.0-SNAPSHOT")
    // The connection to Redis, for stages with SERVER storage. Spring Boot 3.5 would bring older versions of Netty and
    // Reactor with known vulnerabilities.
    implementation("io.lettuce:lettuce-core")
    implementation(platform("io.netty:netty-bom:4.1.142.Final"))
    implementation("io.projectreactor:reactor-core:3.8.10")

    testImplementation("org.springframework.boot:spring-boot-starter-test")
    testImplementation("io.github.prottay-ray:guardian-spring-boot-starter-test:1.0.0-SNAPSHOT")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

tasks.test {
    useJUnitPlatform()
}

tasks.bootJar {
    archiveVersion = ""
}
