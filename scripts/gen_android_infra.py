"""Gradle, GitHub Actions CI, AndroidManifest, resources, and docs for Koto Studio."""

from typing import Dict


def get_infra_files() -> Dict[str, str]:
    return {
        ".gitignore": """*.iml
.gradle
/local.properties
/.idea
.DS_Store
/build
/app/build
/captures
.externalNativeBuild
.cxx
*.jks
*.keystore
keystore.properties
*.apk
*.aab
""",
        "LICENSE": """Apache License
Version 2.0, January 2004
http://www.apache.org/licenses/

Copyright 2026 Koto Studio Contributors

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0
""",
        "settings.gradle.kts": """pluginManagement {
    repositories {
        google {
            content {
                includeGroupByRegex("com\\\\.android.*")
                includeGroupByRegex("com\\\\.google.*")
                includeGroupByRegex("androidx.*")
            }
        }
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "KotoStudio"
include(":app")
""",
        "build.gradle.kts": """plugins {
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.kotlin.android) apply false
    alias(libs.plugins.kotlin.compose) apply false
    alias(libs.plugins.kotlin.serialization) apply false
    alias(libs.plugins.ksp) apply false
}
""",
        "gradle.properties": """org.gradle.jvmargs=-Xmx3072m -Dfile.encoding=UTF-8
org.gradle.parallel=true
org.gradle.caching=true
android.useAndroidX=true
android.nonTransitiveRClass=true
kotlin.code.style=official
""",
        "gradle/libs.versions.toml": """[versions]
agp = "8.7.3"
kotlin = "2.0.21"
ksp = "2.0.21-1.0.27"
coreKtx = "1.15.0"
lifecycle = "2.8.7"
activityCompose = "1.9.3"
composeBom = "2024.11.00"
navigationCompose = "2.8.4"
coroutines = "1.9.0"
room = "2.6.1"
datastore = "1.1.1"
documentfile = "1.0.1"
webkit = "1.12.1"
serializationJson = "1.7.3"
soraEditor = "0.23.6"
junit = "4.13.2"
mockk = "1.13.13"
turbine = "1.2.0"

[libraries]
androidx-core-ktx = { group = "androidx.core", name = "core-ktx", version.ref = "coreKtx" }
androidx-lifecycle-runtime-ktx = { group = "androidx.lifecycle", name = "lifecycle-runtime-ktx", version.ref = "lifecycle" }
androidx-lifecycle-runtime-compose = { group = "androidx.lifecycle", name = "lifecycle-runtime-compose", version.ref = "lifecycle" }
androidx-lifecycle-viewmodel-compose = { group = "androidx.lifecycle", name = "lifecycle-viewmodel-compose", version.ref = "lifecycle" }
androidx-activity-compose = { group = "androidx.activity", name = "activity-compose", version.ref = "activityCompose" }
androidx-compose-bom = { group = "androidx.compose", name = "compose-bom", version.ref = "composeBom" }
androidx-ui = { group = "androidx.compose.ui", name = "ui" }
androidx-ui-graphics = { group = "androidx.compose.ui", name = "ui-graphics" }
androidx-ui-tooling = { group = "androidx.compose.ui", name = "ui-tooling" }
androidx-ui-tooling-preview = { group = "androidx.compose.ui", name = "ui-tooling-preview" }
androidx-material3 = { group = "androidx.compose.material3", name = "material3" }
androidx-material-icons-extended = { group = "androidx.compose.material", name = "material-icons-extended" }
androidx-navigation-compose = { group = "androidx.navigation", name = "navigation-compose", version.ref = "navigationCompose" }
androidx-room-runtime = { group = "androidx.room", name = "room-runtime", version.ref = "room" }
androidx-room-ktx = { group = "androidx.room", name = "room-ktx", version.ref = "room" }
androidx-room-compiler = { group = "androidx.room", name = "room-compiler", version.ref = "room" }
androidx-datastore-preferences = { group = "androidx.datastore", name = "datastore-preferences", version.ref = "datastore" }
androidx-documentfile = { group = "androidx.documentfile", name = "documentfile", version.ref = "documentfile" }
androidx-webkit = { group = "androidx.webkit", name = "webkit", version.ref = "webkit" }
kotlinx-coroutines-android = { group = "org.jetbrains.kotlinx", name = "kotlinx-coroutines-android", version.ref = "coroutines" }
kotlinx-coroutines-test = { group = "org.jetbrains.kotlinx", name = "kotlinx-coroutines-test", version.ref = "coroutines" }
kotlinx-serialization-json = { group = "org.jetbrains.kotlinx", name = "kotlinx-serialization-json", version.ref = "serializationJson" }
sora-editor-bom = { group = "io.github.rosemoe", name = "editor-bom", version.ref = "soraEditor" }
sora-editor = { group = "io.github.rosemoe", name = "editor" }
sora-language-java = { group = "io.github.rosemoe", name = "language-java" }
junit = { group = "junit", name = "junit", version.ref = "junit" }
mockk = { group = "io.mockk", name = "mockk", version.ref = "mockk" }
turbine = { group = "app.cash.turbine", name = "turbine", version.ref = "turbine" }

[plugins]
android-application = { id = "com.android.application", version.ref = "agp" }
kotlin-android = { id = "org.jetbrains.kotlin.android", version.ref = "kotlin" }
kotlin-compose = { id = "org.jetbrains.kotlin.plugin.compose", version.ref = "kotlin" }
kotlin-serialization = { id = "org.jetbrains.kotlin.plugin.serialization", version.ref = "kotlin" }
ksp = { id = "com.google.devtools.ksp", version.ref = "ksp" }
""",
        "gradle/wrapper/gradle-wrapper.properties": """distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\\://services.gradle.org/distributions/gradle-8.10.2-bin.zip
networkTimeout=10000
validateDistributionUrl=true
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
""",
        "gradlew": """#!/bin/sh
#
# Koto Studio Gradle Wrapper launcher script (Gradle 8.10.2).
# Runs gradle-wrapper.jar when present, otherwise delegates to system gradle.
#

APP_HOME="$(cd "$(dirname "$0")" && pwd -P)"
WRAPPER_JAR="$APP_HOME/gradle/wrapper/gradle-wrapper.jar"

if [ -f "$WRAPPER_JAR" ]; then
    if [ -n "$JAVA_HOME" ]; then
        JAVACMD="$JAVA_HOME/bin/java"
    else
        JAVACMD="java"
    fi
    exec "$JAVACMD" -classpath "$WRAPPER_JAR" org.gradle.wrapper.GradleWrapperMain "$@"
elif command -v gradle >/dev/null 2>&1; then
    exec gradle "$@"
else
    echo "ERROR: Neither gradle-wrapper.jar nor system gradle found."
    echo "Run 'gradle wrapper --gradle-version 8.10.2' or build via GitHub Actions (.github/workflows/build.yml)."
    exit 1
fi
""",
        "gradlew.bat": """@echo off
setlocal
set APP_HOME=%~dp0
set WRAPPER_JAR=%APP_HOME%gradle\\wrapper\\gradle-wrapper.jar

if exist "%WRAPPER_JAR%" (
    if defined JAVA_HOME (
        "%JAVA_HOME%\\bin\\java.exe" -classpath "%WRAPPER_JAR%" org.gradle.wrapper.GradleWrapperMain %*
    ) else (
        java -classpath "%WRAPPER_JAR%" org.gradle.wrapper.GradleWrapperMain %*
    )
    exit /b %ERRORLEVEL%
)

where gradle >nul 2>nul
if %ERRORLEVEL%==0 (
    gradle %*
    exit /b %ERRORLEVEL%
)

echo ERROR: Neither gradle-wrapper.jar nor system gradle found.
echo Install Gradle 8.10.2 or run the build in GitHub Actions (.github/workflows/build.yml).
exit /b 1
""",
        ".github/workflows/build.yml": """name: Build Koto Studio APK

on:
  push:
    branches: [ main, master, develop ]
  pull_request:
    branches: [ main, master ]
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: koto-studio-android-${{ github.ref }}
  cancel-in-progress: true

jobs:
  verify-and-build-debug:
    name: Verify, Test, Lint & Build Debug APK
    runs-on: ubuntu-latest
    timeout-minutes: 25

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up JDK 17 (Temurin)
        uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: "17"

      - name: Set up Android SDK (API 35)
        uses: android-actions/setup-android@v3
        with:
          packages: "platforms;android-35 build-tools;35.0.0 platform-tools"

      - name: Set up Gradle 8.10.2 with caching
        uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: "8.10.2"
          cache-read-only: false

      - name: Ensure gradlew is executable
        run: chmod +x ./gradlew

      - name: Verify project structure
        id: check_project
        run: |
          echo "Checking required Gradle and manifest files..."
          test -f settings.gradle.kts
          test -f build.gradle.kts
          test -f app/build.gradle.kts
          test -f app/src/main/AndroidManifest.xml
          test -f gradle/libs.versions.toml
          echo "Project structure OK" >> "$GITHUB_STEP_SUMMARY"

      - name: Compile Debug Kotlin
        id: compile_kotlin
        run: gradle :app:compileDebugKotlin --stacktrace --no-daemon

      - name: Compile Unit Tests Kotlin
        id: compile_tests
        run: gradle :app:compileDebugUnitTestKotlin --stacktrace --no-daemon

      - name: Run Unit Tests
        id: unit_tests
        run: gradle :app:testDebugUnitTest --stacktrace --no-daemon

      - name: Run Android Lint
        id: android_lint
        run: gradle :app:lintDebug --stacktrace --no-daemon

      - name: Assemble Debug APK
        id: assemble_apk
        run: gradle :app:assembleDebug --stacktrace --no-daemon

      - name: Upload Debug APK artifact
        uses: actions/upload-artifact@v4
        with:
          name: Koto-Studio-0.1-debug-apk
          path: app/build/outputs/apk/debug/*.apk
          if-no-files-found: error
          retention-days: 30

      - name: Upload Lint & Test reports
        if: always()
        uses: actions/upload-artifact@v4
        with:
          name: Koto-Studio-0.1-reports
          path: |
            app/build/reports/tests/testDebugUnitTest/
            app/build/reports/lint-results-debug.html
            app/build/reports/lint-results-debug.xml
          if-no-files-found: ignore
          retention-days: 14

      - name: Publish build summary
        if: always()
        run: |
          {
            echo "## Koto Studio Build Summary"
            echo ""
            echo "| Step | Result |"
            echo "| --- | --- |"
            echo "| Project Check | ${{ steps.check_project.outcome }} |"
            echo "| Compile Kotlin | ${{ steps.compile_kotlin.outcome }} |"
            echo "| Compile Unit Tests | ${{ steps.compile_tests.outcome }} |"
            echo "| Unit Tests | ${{ steps.unit_tests.outcome }} |"
            echo "| Android Lint | ${{ steps.android_lint.outcome }} |"
            echo "| Assemble Debug APK | ${{ steps.assemble_apk.outcome }} |"
            echo ""
            if [ "${{ steps.assemble_apk.outcome }}" = "success" ]; then
              APK_SIZE=$(du -h app/build/outputs/apk/debug/*.apk | head -n 1 | cut -f1)
              echo "**Debug APK ready:** \`$APK_SIZE\` (artifact \`Koto-Studio-0.1-debug-apk\`)"
            else
              echo "**Build failed.** Check the failed step logs and uploaded lint/test reports."
            fi
          } >> "$GITHUB_STEP_SUMMARY"
""",
        ".github/workflows/release-apk.yml": """name: Tag Release Debug APK

on:
  push:
    tags:
      - "v*"

permissions:
  contents: write

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: "17"
      - uses: android-actions/setup-android@v3
        with:
          packages: "platforms;android-35 build-tools;35.0.0 platform-tools"
      - uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: "8.10.2"
      - name: Test and assemble APK
        run: gradle :app:testDebugUnitTest :app:assembleDebug --no-daemon
      - name: Attach APK to GitHub Release
        uses: softprops/action-gh-release@v2
        with:
          files: app/build/outputs/apk/debug/*.apk
""",
        "app/build.gradle.kts": """plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.kotlin.serialization)
    alias(libs.plugins.ksp)
}

android {
    namespace = "com.koto.studio"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.koto.studio"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
        vectorDrawables {
            useSupportLibrary = true
        }
    }

    buildTypes {
        debug {
            applicationIdSuffix = ".debug"
            versionNameSuffix = "-debug"
            isMinifyEnabled = false
        }
        release {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
        freeCompilerArgs += listOf(
            "-opt-in=androidx.compose.material3.ExperimentalMaterial3Api",
            "-opt-in=kotlinx.coroutines.ExperimentalCoroutinesApi"
        )
    }

    buildFeatures {
        compose = true
        buildConfig = true
    }

    lint {
        abortOnError = true
        warningsAsErrors = false
        checkReleaseBuilds = false
        htmlReport = true
        xmlReport = true
        disable += setOf("GradleDependency")
    }

    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
        }
    }

    testOptions {
        unitTests.isReturnDefaultValues = true
    }
}

dependencies {
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.lifecycle.runtime.ktx)
    implementation(libs.androidx.lifecycle.runtime.compose)
    implementation(libs.androidx.lifecycle.viewmodel.compose)
    implementation(libs.androidx.activity.compose)
    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.ui)
    implementation(libs.androidx.ui.graphics)
    implementation(libs.androidx.ui.tooling.preview)
    implementation(libs.androidx.material3)
    implementation(libs.androidx.material.icons.extended)
    implementation(libs.androidx.navigation.compose)

    // Coroutines & Serialization
    implementation(libs.kotlinx.coroutines.android)
    implementation(libs.kotlinx.serialization.json)

    // Persistence (Room + DataStore + SAF DocumentFile)
    implementation(libs.androidx.room.runtime)
    implementation(libs.androidx.room.ktx)
    ksp(libs.androidx.room.compiler)
    implementation(libs.androidx.datastore.preferences)
    implementation(libs.androidx.documentfile)

    // Sandboxed Web Preview
    implementation(libs.androidx.webkit)

    // Open-source high-performance Canvas code editor (Sora Editor)
    implementation(platform(libs.sora.editor.bom))
    implementation(libs.sora.editor)
    implementation(libs.sora.language.java)

    // Debug tooling
    debugImplementation(libs.androidx.ui.tooling)

    // Unit testing
    testImplementation(libs.junit)
    testImplementation(libs.kotlinx.coroutines.test)
    testImplementation(libs.mockk)
    testImplementation(libs.turbine)
}
""",
        "app/proguard-rules.pro": """# Koto Studio ProGuard / R8 Rules
-keepattributes *Annotation*,Signature,InnerClasses,EnclosingMethod
-keep class kotlinx.serialization.** { *; }
-keep class com.koto.studio.domain.model.** { *; }
-keep class com.koto.studio.integration.** { *; }
-dontwarn io.github.rosemoe.sora.**
""",
        "app/src/main/AndroidManifest.xml": """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <!-- No broad MANAGE_EXTERNAL_STORAGE permission. Uses Storage Access Framework. -->
    <application
        android:name=".KotoStudioApp"
        android:allowBackup="true"
        android:dataExtractionRules="@xml/data_extraction_rules"
        android:fullBackupContent="@xml/backup_rules"
        android:icon="@mipmap/ic_launcher"
        android:label="@string/app_name"
        android:roundIcon="@mipmap/ic_launcher_round"
        android:supportsRtl="true"
        android:theme="@style/Theme.KotoStudio"
        android:hardwareAccelerated="true">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:windowSoftInputMode="adjustResize"
            android:configChanges="orientation|screenSize|screenLayout|keyboardHidden|keyboard">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>

</manifest>
""",
        "app/src/main/res/values/strings.xml": """<resources>
    <string name="app_name">Koto Studio</string>
    <string name="app_tagline">Мобильная IDE для Android</string>
    <string name="cd_back">Назад</string>
    <string name="cd_menu">Меню</string>
    <string name="cd_search">Поиск</string>
    <string name="cd_settings">Настройки</string>
    <string name="cd_save">Сохранить файл</string>
    <string name="cd_preview">Предпросмотр веб-проекта</string>
    <string name="cd_files_drawer">Дерево файлов</string>
</resources>
""",
        "app/src/main/res/values/colors.xml": """<resources>
    <color name="koto_graphite_bg">#0C0E11</color>
    <color name="koto_surface">#14171C</color>
    <color name="koto_silver">#C8D0DC</color>
    <color name="koto_light_bg">#F4F6F8</color>
</resources>
""",
        "app/src/main/res/values/themes.xml": """<resources>
    <style name="Theme.KotoStudio" parent="android:Theme.Material.NoActionBar">
        <item name="android:windowBackground">@color/koto_graphite_bg</item>
        <item name="android:statusBarColor">@android:color/transparent</item>
        <item name="android:navigationBarColor">@android:color/transparent</item>
    </style>
</resources>
""",
        "app/src/main/res/xml/backup_rules.xml": """<?xml version="1.0" encoding="utf-8"?>
<full-backup-content>
    <exclude domain="database" path="koto_studio.db" />
    <exclude domain="file" path="backups/" />
</full-backup-content>
""",
        "app/src/main/res/xml/data_extraction_rules.xml": """<?xml version="1.0" encoding="utf-8"?>
<data-extraction-rules>
    <cloud-backup>
        <exclude domain="file" path="backups/" />
    </cloud-backup>
    <device-transfer>
        <include domain="sharedpref" path="." />
    </device-transfer>
</data-extraction-rules>
""",
        "app/src/main/res/drawable/ic_launcher_background.xml": """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#0C0E11"
        android:pathData="M0,0h108v108h-108z" />
    <path
        android:fillColor="#171B22"
        android:pathData="M0,0L108,0L108,58L0,92Z" />
</vector>
""",
        "app/src/main/res/drawable/ic_launcher_foreground.xml": """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <!-- Minimalist Koto geometric mark in brushed silver -->
    <path
        android:fillColor="#E4E8EE"
        android:pathData="M34,28h9v23l21,-23h12L52,54l25,26H64L43,57v23h-9z" />
    <path
        android:fillColor="#8E98A8"
        android:pathData="M30,84h48v2H30z" />
</vector>
""",
        "app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml": """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
""",
        "app/src/main/res/mipmap-anydpi-v26/ic_launcher_round.xml": """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
""",
        "README.md": """# Koto Studio 0.1

Самостоятельное нативное Android-приложение (Kotlin + Jetpack Compose + Material 3) — мобильная IDE для разработки программного обеспечения.
Целевое устройство: **OnePlus Ace 3** (Snapdragon 8 Gen 2, 16 ГБ RAM, дисплей 120 Гц).

## Возможности версии 0.1

- **Редактор кода на базе Sora Editor (`io.github.rosemoe:editor`)**: аппаратный Canvas-рендеринг вместо обычного `TextField`, нумерация строк, перенос длинных строк, настраиваемый шрифт/размер/табуляция, подсветка текущей строки, отмена/повтор, поиск и замена, переход к строке, комментирование.
- **Поддержка 19 языков (определение и токенизация подсветки)**: Kotlin, Java, Python, JavaScript, TypeScript, HTML, CSS, C, C++, Rust, Go, PHP, SQL, JSON, XML, YAML, Markdown, Gradle, Bash. *Примечание: подсветка синтаксиса не означает наличие локального компилятора для каждого языка.*
- **Мобильная панель разработчика**: быстрый ввод скобок, кавычек, операторов, `;`, `Tab`, стрелки курсора, отмена/повтор и сохранение. Поддержка аппаратных клавиатур (Ctrl+S, Ctrl+F, Ctrl+Z, Ctrl+Shift+Z, Ctrl+G, Ctrl+/).
- **Файловый менеджер через SAF**: системный выбор директорий с сохранением разрешений, дерево файлов, создание/переименование/копирование/перемещение/удаление, поиск по имени и содержимому, обработка отозванных разрешений. Без `MANAGE_EXTERNAL_STORAGE`.
- **9 реальных шаблонов проектов**: Пустой, Python, HTML/CSS/JS, Kotlin, Java, Node.js, Android Kotlin, C++, JSON.
- **Изолированный Web Preview**: запуск `index.html` с локальными ресурсами, сбор ошибок JavaScript, мобильный/широкий режим и масштаб. Никаких привилегированных `@JavascriptInterface`.
- **Безопасный ProjectManager**: импорт и экспорт ZIP с защитой от Zip Slip, резервные копии и восстановление, история изменений редактора, восстановление несохранённых файлов, проверка конфликтов.
- **Реальная диагностика**: проверка JSON, XML/HTML тегов, парных скобок, кавычек и отступов YAML. Никаких фиктивных ошибок.
- **Дизайн-система Koto Studio**: графит, глубокий чёрный и серебристые акценты, жидкое стекло для навигации и меню, 3 темы (Dark, Light, AMOLED).
- **Готовность к будущей интеграции ИИ и Koto Bridge**: чистые интерфейсы в пакете `integration/`, без фиктивных кнопок ИИ.

## Быстрая сборка

Подробная инструкция — в [BUILD.md](./BUILD.md).
Описание архитектуры — в [ARCHITECTURE.md](./ARCHITECTURE.md).
Автоматическая сборка APK настроена в `.github/workflows/build.yml`.
""",
        "BUILD.md": """# Инструкция по сборке Koto Studio

## Требования

- **JDK**: 17 (Temurin рекомендуется)
- **Gradle**: 8.10.2
- **Android SDK**: API 35 (`platforms;android-35`, `build-tools;35.0.0`, `platform-tools`)
- **minSdk**: 26 (Android 8.0)

## Сборка через GitHub Actions (рекомендуется)

1. Создайте репозиторий на GitHub и загрузите содержимое архива `Koto-Studio-0.1.zip`.
2. Перейдите во вкладку **Actions** → workflow **Build Koto Studio APK** запустится автоматически при пуше в `main`, `master` или `develop`.
3. После завершения скачайте готовый APK из раздела **Artifacts → Koto-Studio-0.1-debug-apk**.
4. Сводка проверок (Kotlin compilation, Unit tests, Android Lint, Debug APK) отобразится прямо на странице запуска.

## Локальная сборка

```bash
# Если в системе установлен Gradle 8.10.2, можно сгенерировать gradle-wrapper.jar:
gradle wrapper --gradle-version 8.10.2

# Проверка и сборка
./gradlew :app:compileDebugKotlin
./gradlew :app:compileDebugUnitTestKotlin
./gradlew :app:testDebugUnitTest
./gradlew :app:lintDebug
./gradlew :app:assembleDebug
```

Готовый файл появится по пути:
`app/build/outputs/apk/debug/app-debug.apk`

## Установка на OnePlus Ace 3

```bash
adb install -r app/build/outputs/apk/debug/app-debug.apk
```
""",
        "ARCHITECTURE.md": """# Архитектура Koto Studio

Проект построен по схеме **MVVM + Clean Subsystem Separation** (Kotlin Coroutines, StateFlow, Room, DataStore, Storage Access Framework).

## Пакеты `app/src/main/java/com/koto/studio/`

| Пакет | Назначение |
| --- | --- |
| `core/` | `AppResult`, диспетчеры корутин, безопасные операции с путями (`FileSafetyUtils`), хоткеи, контроль производительности |
| `domain/` | Независимые модели (`CodeLanguage`, `Project`, `EditorTab`, `DiagnosticItem`, `StudioSettings`) и интерфейсы репозиториев |
| `data/` | Room БД (`projects`, `file_history`, `unsaved_drafts`), DataStore для настроек, реализации репозиториев |
| `editor/` | Детектор 19 языков, токенизатор подсветки, фолдинг блоков, парные скобки, авто-отступы, комментирование, поиск/замена, Undo/Redo стек, чтение больших файлов, `SoraCodeEditorHost` |
| `projects/` | `ProjectManager`, 9 шаблонов проектов, `SafeZipManager` (Zip Slip защита), бэкапы, обнаружение конфликтов |
| `filesystem/` | `SafFileTreeManager`, асинхронный поиск по имени и содержимому, сортировка узлов |
| `preview/` | Изолированный WebView (`WebPreviewHost`) с перехватом локальных ресурсов и консолью JS-ошибок |
| `diagnostics/` | Реальный анализатор JSON, XML/HTML, скобок, строк и отступов YAML |
| `settings/` | `SettingsViewModel`, экран настроек и экспорт диагностики |
| `integration/` | Контракты будущей ИИ-системы (`AiProvider`, `DiffEngine`, `CodePatch`, `ToolRegistry` и др.) и IPC-контракт `KotoBridgeContract` |
| `ui/` | Дизайн-система Koto Studio (Graphite Dark / Light / AMOLED), компоненты, экраны `HomeScreen`, `EditorWorkspaceScreen`, `WebPreviewScreen` |
| `navigation/` | Маршруты и адаптивная навигация (портрет / ландшафт) |

## Безопасность

- Нет `MANAGE_EXTERNAL_STORAGE` — доступ только к папкам, выбранным пользователем через SAF.
- Защита от Zip Slip (`canonicalPath` проверка) при распаковке архивов.
- Web Preview работает без привилегированных `@JavascriptInterface`, доступ к `content://` и приватным файлам закрыт.
- В репозитории нет API-ключей, паролей и сертификатов подписи.
""",
    }
