subprojects {
    repositories {
        // Until the SDK is on Maven Central: ./gradlew publishToMavenLocal in guardian-java-sdk.
        mavenLocal {
            content { includeGroup("io.github.prottay-ray") }
        }
        mavenCentral()
    }
}
