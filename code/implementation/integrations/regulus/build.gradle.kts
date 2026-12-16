// Sketch: Google ADK (Java) payment agent with regulus controls.
// Reference: Implementation & Operations, IMP-10, IMP-16, IMP-21;
// Governance & Risk, GOV-4, GOV-5. See README.md.
plugins {
    java
    application
}

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }
}

// regulus is not on Maven Central yet (regulus issue #6). Build it from source
// at the pinned commit and run `./gradlew publishToMavenLocal` there first.
val regulusVersion = providers.gradleProperty("regulusVersion").getOrElse("0.2.0-SNAPSHOT")
// The ADK version regulus 0.2.0-SNAPSHOT is built and tested against.
val adkVersion = providers.gradleProperty("adkVersion").getOrElse("1.2.0")

repositories {
    mavenLocal {
        content { includeGroup("group.esploro") }
    }
    mavenCentral()
}

dependencies {
    implementation("com.google.adk:google-adk:$adkVersion")
    implementation("group.esploro:regulus-ai-adk-plugins:$regulusVersion")
    implementation("group.esploro:regulus-ai-observability:$regulusVersion")
    implementation("group.esploro:regulus-ai-compliance:$regulusVersion")

    testImplementation(platform("org.junit:junit-bom:5.11.4"))
    testImplementation("org.junit.jupiter:junit-jupiter")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

application {
    mainClass = "com.bank.agent.regulus.PaymentAgentApp"
}

tasks.test {
    useJUnitPlatform()
}
