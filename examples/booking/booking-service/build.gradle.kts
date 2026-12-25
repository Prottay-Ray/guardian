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
    implementation("io.github.prottayray:guardian-spring-boot-starter:1.0.0-SNAPSHOT")
    // The connection to Redis, for stages with SERVER storage.
    implementation("io.lettuce:lettuce-core")
}

tasks.bootJar {
    archiveVersion = ""
}
