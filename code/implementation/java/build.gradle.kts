// Implementation & Operations: Java platform build
// Reference: Chapters IMP-3, IMP-4, IMP-5, IMP-6, IMP-7, IMP-10, IMP-13, IMP-14, IMP-21
//
// Spring Boot 3.5.x is used because LangChain4j's Spring integration targets
// it. Spring Boot 3.5 open-source support ended on 30 June 2026; moving to
// Spring Boot 4.x is tracked as a help-wanted issue.
//
//   gradle build            # compile + unit tests (no API keys, no database)
//   gradle bootRun          # needs LLM_OPENAI_API_KEY or LLM_ANTHROPIC_API_KEY

plugins {
    java
    id("org.springframework.boot") version "3.5.16"
    id("io.spring.dependency-management") version "1.1.7"
}

group = "com.bank"
version = "0.2.0"

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }
}

repositories {
    mavenCentral()
}

val langchain4jVersion = "1.25.0"
val langchain4jBetaVersion = "1.25.0-beta35"
val resilience4jVersion = "2.4.0"

dependencyManagement {
    imports {
        mavenBom("dev.langchain4j:langchain4j-bom:$langchain4jVersion")
    }
}

dependencies {
    // Spring Boot
    implementation("org.springframework.boot:spring-boot-starter-web")
    implementation("org.springframework.boot:spring-boot-starter-actuator")
    implementation("org.springframework.boot:spring-boot-starter-validation")
    implementation("org.springframework.boot:spring-boot-starter-aop") // Resilience4j annotations

    // LangChain4j 1.x
    implementation("dev.langchain4j:langchain4j")
    implementation("dev.langchain4j:langchain4j-open-ai")
    implementation("dev.langchain4j:langchain4j-anthropic")
    implementation("dev.langchain4j:langchain4j-pgvector:$langchain4jBetaVersion")

    // Resilience and caching
    implementation("io.github.resilience4j:resilience4j-spring-boot3:$resilience4jVersion")
    implementation("com.github.ben-manes.caffeine:caffeine")

    // Observability
    implementation("io.micrometer:micrometer-registry-prometheus")

    implementation("org.postgresql:postgresql") // PGSimpleDataSource for the optional RAG service
    annotationProcessor("org.springframework.boot:spring-boot-configuration-processor")

    testImplementation("org.springframework.boot:spring-boot-starter-test")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

tasks.withType<Test> {
    useJUnitPlatform()
}
