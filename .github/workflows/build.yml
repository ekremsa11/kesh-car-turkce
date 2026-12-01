name: Build Android APK

on:
  workflow_dispatch:
  push:
    branches:
      - main

env:
  BASE_REPO: "Kesh-2k/kesh-car-launcher"
  BASE_REPO_BRANCH: "main"

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout your repo
        uses: actions/checkout@v4
        with:
          path: overlay_src

      - name: Clone base Android project
        uses: actions/checkout@v4
        with:
          repository: ${{ env.BASE_REPO }}
          ref: ${{ env.BASE_REPO_BRANCH }}
          path: work

      - name: Merge overlay files (fix.py & car assets)
        run: |
          cp -f overlay_src/fix.py work/fix.py
          [ -f overlay_src/car_off.png ] && cp -f overlay_src/car_off.png work/car_off.png || true
          [ -f overlay_src/car_on.png ] && cp -f overlay_src/car_on.png work/car_on.png || true

      - name: Setup JDK 17
        uses: actions/setup-java@v4
        with:
          java-version: "17"
          distribution: "temurin"

      - name: Setup Android SDK
        uses: android-actions/setup-android@v4

      - name: Install SDK packages
        run: |
          yes | sdkmanager --licenses >/dev/null || true
          sdkmanager "platform-tools" "platforms;android-34" "build-tools;34.0.0"

      - name: Setup Gradle
        uses: gradle/actions/setup-gradle@v4

      - name: Apply fixes
        working-directory: work
        run: python3 fix.py

      - name: Build Debug APK
        working-directory: work
        run: |
          if [ ! -f gradlew ]; then
            gradle wrapper --gradle-version 8.7
          fi
          chmod +x gradlew
          ./gradlew assembleDebug --no-daemon

      - name: Upload APK
        if: success()
        uses: actions/upload-artifact@v4
        with:
          name: kesh-car-turkce-apk
          path: work/**/build/outputs/apk/debug/*.apk
