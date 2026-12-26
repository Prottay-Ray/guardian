plugins {
    java
    id("org.springframework.boot") version "4.2.1"
}

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(17)
    }
}

dependencies {
    implementation(platform("org.springframework.boot:spring-boot-dependencies:4.2.1"))
    implementation("org.springframework.boot:spring-boot-starter-webmvc")
    // Metrics for Prometheus. Guardian adds its own when these are there.
    implementation("org.springframework.boot:spring-boot-starter-actuator")
    runtimeOnly("io.micrometer:micrometer-registry-prometheus")
    implementation("io.github.prottay-ray:guardian-spring-boot-starter:1.0.0-SNAPSHOT")
    // The connection to Redis, for stages with SERVER storage.
    implementation("io.lettuce:lettuce-core")
}

tasks.bootJar {
    archiveVersion = ""
}
