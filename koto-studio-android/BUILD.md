# Инструкция по сборке Koto Studio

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
