# Инструкция по сборке Koto Studio 0.2

## Требования

- **JDK**: 17 (Temurin рекомендуется)
- **Python**: 3.12 (обязателен для Chaquopy 17.2.0 — версия buildPython должна совпадать с runtime `version = "3.12"`)
- **Gradle**: 8.11.1
- **Android SDK**: API 35 (`platforms;android-35`, `build-tools;35.0.0`, `platform-tools`)
- **minSdk**: 26 (Android 8.0)

## Сборка через GitHub Actions (рекомендуется)

1. Загрузите содержимое архива `Koto-Studio-0.2.zip` в репозиторий GitHub (или обновите `koto-studio-android/` и `.github/workflows/`).
2. Во вкладке **Actions** запустится workflow **Build Koto Studio APK** (JDK 17 + Python 3.12 + Android SDK 35 + Gradle 8.11.1).
3. После завершения скачайте готовый APK из **Artifacts → Koto-Studio-0.2-debug-apk**.
4. Сводка шагов и отчёты (unit tests, lintDebug) публикуются в **Artifacts → Koto-Studio-0.2-reports**.

## Включение тяжёлых нативных Python-пакетов (ARM64)

Отредактируйте `app/build.gradle.kts` в блоке `chaquopy.defaultConfig.pip`:

```kotlin
pip {
    install("requests")
    install("rich")
    install("sympy")
    // Раскомментируйте нужные пакеты и пересоберите APK:
    // install("numpy")
    // install("pillow")
    // install("matplotlib")
}
```

## Локальная сборка

```bash
gradle wrapper --gradle-version 8.11.1
./gradlew :app:compileDebugKotlin
./gradlew :app:compileDebugUnitTestKotlin
./gradlew :app:testDebugUnitTest
./gradlew :app:lintDebug
./gradlew :app:assembleDebug
```

Готовый файл: `app/build/outputs/apk/debug/app-debug.apk`.
Установка на OnePlus Ace 3:

```bash
adb install -r app/build/outputs/apk/debug/app-debug.apk
```
