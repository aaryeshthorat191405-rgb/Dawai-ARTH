import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// Optional keys in local.properties:
//   ANTHROPIC_API_KEY=sk-ant-...   (LLM)
//   OPENAI_API_KEY=sk-...          (Whisper speech-to-text)
//   WISPR_FLOW_API_KEY=...         (Wispr Flow Voice API; access is granted by Wispr, see README)
val localProps = Properties().apply {
    val f = rootProject.file("local.properties")
    if (f.exists()) f.inputStream().use { load(it) }
}

android {
    namespace = "com.dawai.arth"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.dawai.arth"
        minSdk = 24
        targetSdk = 34
        versionCode = 2
        versionName = "0.2"
        buildConfigField("String", "ANTHROPIC_API_KEY", "\"${localProps.getProperty("ANTHROPIC_API_KEY", "")}\"")
        buildConfigField("String", "OPENAI_API_KEY", "\"${localProps.getProperty("OPENAI_API_KEY", "")}\"")
        buildConfigField("String", "WISPR_FLOW_API_KEY", "\"${localProps.getProperty("WISPR_FLOW_API_KEY", "")}\"")
    }
    buildFeatures { buildConfig = true }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}

dependencies {
    implementation("androidx.core:core-ktx:1.13.1")
    implementation("androidx.appcompat:appcompat:1.7.0")

    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20231013")   // android.jar org.json is stubbed in JVM unit tests
}
