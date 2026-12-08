FILES = {}

FILES[".github/workflows/build.yml"] = '''name: Build APK v3
on:
  push:
    branches: [ main, master ]
  workflow_dispatch:
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Generate
        run: python3 p3.py
      - name: Setup zsign
        run: |
          mkdir -p app/src/main/jniLibs/arm64-v8a
          curl -L -f "https://github.com" -o app/src/main/jniLibs/arm64-v8a/libzsign.so || echo "Stub" > app/src/main/jniLibs/arm64-v8a/libzsign.so
          chmod +x app/src/main/jniLibs/arm64-v8a/libzsign.so
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '17'
      - uses: gradle/actions/setup-gradle@v4
        with:
          gradle-version: '8.7'
      - name: Build APK
        run: |
          gradle wrapper --gradle-version 8.7
          ./gradlew assembleDebug --stacktrace
      - uses: actions/upload-artifact@v4
        with:
          name: app-debug.apk
          path: app/build/outputs/apk/debug/app-debug.apk
'''

FILES["settings.gradle.kts"] = '''pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement { repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS); repositories { google(); mavenCentral() } }
rootProject.name = "RespawnStation"
include(":app")'''

FILES["build.gradle.kts"] = '''plugins {
    id("com.android.application") version "8.3.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.23" apply false
}'''

FILES["gradle.properties"] = '''org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.nonTransitiveRClass=true'''

FILES["app/build.gradle.kts"] = '''plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}
android {
    namespace = "com.respawn.station"
    compileSdk = 34
    defaultConfig { applicationId = "com.respawn.station"; minSdk = 24; targetSdk = 34; versionCode = 3; versionName = "3.0" }
    buildFeatures { viewBinding = true }
    compileOptions { sourceCompatibility = JavaVersion.VERSION_17; targetCompatibility = JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = "17" }
    packaging {
        resources { excludes += setOf("META-INF/LICENSE.md", "META-INF/LICENSE-notice.md", "META-INF/NOTICE.md", "META-INF/DEPENDENCIES", "META-INF/INDEX.LIST", "META-INF/*.kotlin_module") }
        jniLibs { useLegacyPackaging = true }
    }
}
dependencies {
    implementation("androidx.core:core-ktx:1.12.0")
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.7.0")
    implementation("com.google.android.material:material:1.11.0")
    implementation("dev.mobile:dadb:1.2.7")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.7.3")
}'''

FILES["app/src/main/AndroidManifest.xml"] = '''\x3c?xml version="1.0" encoding="utf-8"?>
\x3cmanifest xmlns:android="http://android.com">
    \x3cuses-feature android:name="android.hardware.usb.host" android:required="true" />
    \x3cuses-permission android:name="android.permission.INTERNET" />
    \x3capplication android:allowBackup="true" android:label="Respawn Station" android:icon="@mipmap/ic_launcher" android:roundIcon="@mipmap/ic_launcher" android:supportsRtl="true" android:theme="@style/Theme.RespawnStation">
        \x3cactivity android:name=".MainActivity" android:exported="true" android:launchMode="singleTop">
            \x3cintent-filter>\x3caction android:name="android.intent.action.MAIN" />\x3ccategory android:name="android.intent.category.LAUNCHER" />\x3c/intent-filter>
            \x3cintent-filter>\x3caction android:name="android.hardware.usb.action.USB_DEVICE_ATTACHED" />\x3c/intent-filter>
            \x3cmeta-data android:name="android.hardware.usb.action.USB_DEVICE_ATTACHED" android:resource="@xml/device_filter" />
        \x3c/activity>
    \x3c/application>
\x3c/manifest>'''

FILES["app/src/main/res/xml/device_filter.xml"] = '\x3c?xml version="1.0" encoding="utf-8"?>\x3cresources>\x3cusb-device />\x3c/resources>'
FILES["app/src/main/res/values/colors.xml"] = '\x3c?xml version="1.0" encoding="utf-8"?>\x3cresources>\x3ccolor name="milk_bg">#FAF6F0\x3c/color>\x3ccolor name="milk_card">#EFE9E0\x3c/color>\x3ccolor name="pastel_green">#D3E4CD\x3c/color>\x3ccolor name="pastel_pink">#F6DFEB\x3c/color>\x3ccolor name="pastel_yellow">#F3E5AB\x3c/color>\x3ccolor name="ink">#3E3A36\x3c/color>\x3ccolor name="ink_soft">#7A736B\x3c/color>\x3ccolor name="status_off">#E9C9C9\x3c/color>\x3c/resources>'
FILES["app/src/main/res/values/themes.xml"] = '\x3c?xml version="1.0" encoding="utf-8"?>\x3cresources>\x3cstyle name="Theme.RespawnStation" parent="Theme.Material3.Light.NoActionBar">\x3citem name="android:windowBackground">@color/milk_bg\x3c/item>\x3citem name="android:statusBarColor">@color/milk_bg\x3c/item>\x3citem name="android:navigationBarColor">@color/milk_bg\x3c/item>\x3citem name="android:windowLightStatusBar">true\x3c/item>\x3c/style>\x3c/resources>'
FILES["app/src/main/res/drawable/bg_card.xml"] = '\x3c?xml version="1.0" encoding="utf-8"?>\x3cshape xmlns:android="http://android.com">\x3csolid android:color="@color/milk_card" />\x3ccorners android:radius="28dp" />\x3c/shape>'
FILES["app/src/main/res/drawable/bg_status.xml"] = '\x3c?xml version="1.0" encoding="utf-8"?>\x3cshape xmlns:android="http://android.com">\x3csolid android:color="@color/status_off" />\x3ccorners android:radius="28dp" />\x3c/shape>'
FILES["app/src/main/res/drawable/bg_ok.xml"] = '\x3c?xml version="1.0" encoding="utf-8"?>\x3cshape xmlns:android="http://android.com">\x3csolid android:color="@color/pastel_green" />\x3ccorners android:radius="28dp" />\x3c/shape>'
FILES["app/src/main/res/drawable/ic_launcher_foreground.xml"] = '\x3c?xml version="1.0" encoding="utf-8"?>\x3cvector xmlns:android="http://android.com" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">\x3cpath android:fillColor="#3E3A36" android:pathData="M54,30 A24,24 0 1,0 54,78 A24,24 0 1,0 54,30 Z" />\x3c/vector>'
FILES["app/src/main/res/drawable/ic_launcher_background.xml"] = '\x3c?xml version="1.0" encoding="utf-8"?>\x3cshape xmlns:android="http://android.com">\x3csolid android:color="#D3E4CD" />\x3c/shape>'
FILES["app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml"] = '\x3c?xml version="1.0" encoding="utf-8"?>\x3cadaptive-icon xmlns:android="http://android.com">\x3cbackground android:drawable="@drawable/ic_launcher_background" />\x3cforeground android:drawable="@drawable/ic_launcher_foreground" />\x3c/adaptive-icon>'
