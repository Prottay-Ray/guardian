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
    implementation("io.github.prottayray:guardian-spring-boot-starter:1.0.0-SNAPSHOT")
}

tasks.bootJar {
    archiveVersion = ""
}
