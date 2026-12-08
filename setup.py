
#!/usr/bin/env python3
# setup.py v2.0 — генератор проекта Respawn Station (Kotlin, Android) + GitHub Actions
# v2.0: реальный ADB (dadb) + модуль Apple/IPA.
# Примечание: dadb 1.2.7 работает по TCP (Dadb.discover()/Dadb.create()), у него нет USB-транспорта.
# Телефон должен быть доступен как ADB-хост: "Беспроводная отладка" (host:port) или adb tcpip 5555.
import os

FILES = {}

FILES[".github/workflows/build.yml"] = r'''name: Build APK
on:
  push:
    branches: [ main, master ]
  pull_request:
  workflow_dispatch:
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: '17'
      - uses: android-actions/setup-android@v3
      - name: Install SDK packages
        run: |
          yes | sdkmanager --licenses > /dev/null || true
          sdkmanager "platforms;android-34" "build-tools;34.0.0" "platform-tools"
      - uses: gradle/actions/setup-gradle@v3
        with:
          gradle-version: '8.7'
      - name: Generate Gradle wrapper
        run: gradle wrapper --gradle-version 8.7
      - name: Build debug APK
        run: ./gradlew assembleDebug --stacktrace
      - uses: actions/upload-artifact@v4
        with:
          name: app-debug.apk
          path: app/build/outputs/apk/debug/app-debug.apk
'''

FILES["settings.gradle.kts"] = r'''pluginManagement {
    repositories {
        google()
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
rootProject.name = "RespawnStation"
include(":app")
'''

FILES["build.gradle.kts"] = r'''plugins {
    id("com.android.application") version "8.3.2" apply false
    id("org.jetbrains.kotlin.android") version "1.9.23" apply false
}
'''

FILES["gradle.properties"] = r'''org.gradle.jvmargs=-Xmx2048m -Dfile.encoding=UTF-8
android.useAndroidX=true
android.nonTransitiveRClass=true
kotlin.code.style=official
'''

FILES[".gitignore"] = r'''*.iml
.gradle/
local.properties
.idea/
build/
captures/
.externalNativeBuild/
.cxx/
'''

FILES["app/build.gradle.kts"] = r'''plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.respawn.station"
    compileSdk = 34

    defaultConfig {
        applicationId = "com.respawn.station"
        minSdk = 24
        targetSdk = 34
        versionCode = 2
        versionName = "2.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }
    buildFeatures {
        viewBinding = true
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
    packaging {
        resources {
            excludes += "/META-INF/{AL2.0,LGPL2.1}"
            excludes += "META-INF/DEPENDENCIES"
            excludes += "META-INF/INDEX.LIST"
        }
    }
}

dependencies {
    implementation("androidx.core:core-ktx:1.12.0")
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.7.0")
    implementation("com.google.android.material:material:1.11.0")
    implementation("dev.mobile:dadb:1.2.7")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.7.3")
}
'''

FILES["app/proguard-rules.pro"] = "# Respawn Station proguard rules\n"

FILES["app/src/main/AndroidManifest.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-feature
        android:name="android.hardware.usb.host"
        android:required="true" />

    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />

    <application
        android:allowBackup="true"
        android:label="@string/app_name"
        android:icon="@mipmap/ic_launcher"
        android:roundIcon="@mipmap/ic_launcher"
        android:supportsRtl="true"
        android:usesCleartextTraffic="true"
        android:theme="@style/Theme.RespawnStation">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:launchMode="singleTop">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
            <intent-filter>
                <action android:name="android.hardware.usb.action.USB_DEVICE_ATTACHED" />
            </intent-filter>
            <meta-data
                android:name="android.hardware.usb.action.USB_DEVICE_ATTACHED"
                android:resource="@xml/device_filter" />
        </activity>
    </application>
</manifest>
'''

FILES["app/src/main/res/xml/device_filter.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <usb-device />
</resources>
'''

FILES["app/src/main/res/values/strings.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <string name="app_name">Respawn Station</string>
    <string name="subtitle">Станция твиков по USB OTG · v2.0</string>
    <string name="usb_none">USB: устройство не подключено</string>
    <string name="usb_wait">USB: ожидание разрешения…</string>
    <string name="usb_denied">USB: доступ запрещён</string>
    <string name="usb_ok">USB: подключено</string>
    <string name="btn_anim">Ускорить анимации</string>
    <string name="btn_clean">Очистка мусора</string>
    <string name="btn_ratio">Экран 4:3</string>
    <string name="btn_diag">Диагностика</string>
    <string name="btn_ipa">Выбрать и установить .IPA</string>
    <string name="hint_host">ADB хост:порт (пусто — авто-поиск)</string>
    <string name="hint_pkg">Пакет для удаления (com.example.app)</string>
    <string name="log_title">Журнал</string>
</resources>
'''

FILES["app/src/main/res/values/colors.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="milk_bg">#FAF6F0</color>
    <color name="milk_card">#EFE9E0</color>
    <color name="pastel_green">#D3E4CD</color>
    <color name="pastel_pink">#F6DFEB</color>
    <color name="pastel_yellow">#F3E5AB</color>
    <color name="ink">#3E3A36</color>
    <color name="ink_soft">#7A736B</color>
    <color name="status_off">#E9C9C9</color>
</resources>
'''

FILES["app/src/main/res/values/themes.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <style name="Theme.RespawnStation" parent="Theme.Material3.Light.NoActionBar">
        <item name="android:windowBackground">@color/milk_bg</item>
        <item name="android:statusBarColor">@color/milk_bg</item>
        <item name="android:navigationBarColor">@color/milk_bg</item>
        <item name="android:windowLightStatusBar">true</item>
        <item name="colorPrimary">@color/pastel_green</item>
        <item name="colorOnPrimary">@color/ink</item>
    </style>
</resources>
'''

FILES["app/src/main/res/drawable/bg_card.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="@color/milk_card" />
    <corners android:radius="28dp" />
</shape>
'''

FILES["app/src/main/res/drawable/bg_status.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="@color/status_off" />
    <corners android:radius="28dp" />
</shape>
'''

FILES["app/src/main/res/drawable/bg_ok.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="@color/pastel_green" />
    <corners android:radius="28dp" />
</shape>
'''

FILES["app/src/main/res/drawable/ic_launcher_foreground.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path android:fillColor="#3E3A36"
        android:pathData="M54,30 A24,24 0 1,0 54,78 A24,24 0 1,0 54,30 Z M54,38 A16,16 0 1,1 54,70 A16,16 0 1,1 54,38 Z" />
</vector>
'''

FILES["app/src/main/res/drawable/ic_launcher_background.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#D3E4CD" />
</shape>
'''

FILES["app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@drawable/ic_launcher_background" />
    <foreground android:drawable="@drawable/ic_launcher_foreground" />
</adaptive-icon>
'''

FILES["app/src/main/res/mipmap-anydpi/ic_launcher.xml"] = FILES["app/src/main/res/mipmap-anydpi-v26/ic_launcher.xml"]

FILES["app/src/main/res/layout/activity_main.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<ScrollView xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="@color/milk_bg"
    android:fillViewport="true">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical"
        android:padding="20dp">

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:text="@string/app_name"
            android:textColor="@color/ink"
            android:textSize="28sp"
            android:textStyle="bold" />

        <TextView
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginTop="2dp"
            android:text="@string/subtitle"
            android:textColor="@color/ink_soft"
            android:textSize="14sp" />

        <LinearLayout
            android:id="@+id/statusBar"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="18dp"
            android:background="@drawable/bg_status"
            android:orientation="vertical"
            android:padding="18dp">

            <TextView
                android:id="@+id/tvStatus"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:text="@string/usb_none"
                android:textColor="@color/ink"
                android:textSize="16sp"
                android:textStyle="bold" />

            <TextView
                android:id="@+id/tvDevice"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="6dp"
                android:text="—"
                android:textColor="@color/ink"
                android:textSize="14sp" />

            <TextView
                android:id="@+id/tvIds"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="2dp"
                android:text="VendorID: —  |  ProductID: —"
                android:textColor="@color/ink_soft"
                android:textSize="13sp" />
        </LinearLayout>

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="16dp"
            android:background="@drawable/bg_card"
            android:orientation="vertical"
            android:padding="14dp">

            <EditText
                android:id="@+id/etHost"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:hint="@string/hint_host"
                android:inputType="textUri"
                android:maxLines="1"
                android:textColor="@color/ink"
                android:textColorHint="@color/ink_soft"
                android:textSize="14sp" />

            <EditText
                android:id="@+id/etPackage"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:hint="@string/hint_pkg"
                android:inputType="textUri"
                android:maxLines="1"
                android:textColor="@color/ink"
                android:textColorHint="@color/ink_soft"
                android:textSize="14sp" />
        </LinearLayout>

        <com.google.android.material.button.MaterialButton
            android:id="@+id/btnAnim"
            android:layout_width="match_parent"
            android:layout_height="72dp"
            android:layout_marginTop="16dp"
            android:text="@string/btn_anim"
            android:textAllCaps="false"
            android:textColor="@color/ink"
            android:textSize="17sp"
            app:backgroundTint="@color/pastel_green"
            app:cornerRadius="28dp" />

        <com.google.android.material.button.MaterialButton
            android:id="@+id/btnClean"
            android:layout_width="match_parent"
            android:layout_height="72dp"
            android:layout_marginTop="12dp"
            android:text="@string/btn_clean"
            android:textAllCaps="false"
            android:textColor="@color/ink"
            android:textSize="17sp"
            app:backgroundTint="@color/pastel_pink"
            app:cornerRadius="28dp" />

        <com.google.android.material.button.MaterialButton
            android:id="@+id/btnRatio"
            android:layout_width="match_parent"
            android:layout_height="72dp"
            android:layout_marginTop="12dp"
            android:text="@string/btn_ratio"
            android:textAllCaps="false"
            android:textColor="@color/ink"
            android:textSize="17sp"
            app:backgroundTint="@color/pastel_yellow"
            app:cornerRadius="28dp" />

        <com.google.android.material.button.MaterialButton
            android:id="@+id/btnDiag"
            android:layout_width="match_parent"
            android:layout_height="72dp"
            android:layout_marginTop="12dp"
            android:text="@string/btn_diag"
            android:textAllCaps="false"
            android:textColor="@color/ink"
            android:textSize="17sp"
            app:backgroundTint="@color/pastel_green"
            app:cornerRadius="28dp" />

        <com.google.android.material.button.MaterialButton
            android:id="@+id/btnIpa"
            android:layout_width="match_parent"
            android:layout_height="72dp"
            android:layout_marginTop="12dp"
            android:enabled="false"
            android:text="@string/btn_ipa"
            android:textAllCaps="false"
            android:textColor="@color/ink"
            android:textSize="17sp"
            app:backgroundTint="@color/pastel_pink"
            app:cornerRadius="28dp" />

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="16dp"
            android:background="@drawable/bg_card"
            android:orientation="vertical"
            android:padding="18dp">

            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:text="@string/log_title"
                android:textColor="@color/ink"
                android:textSize="16sp"
                android:textStyle="bold" />

            <TextView
                android:id="@+id/tvLog"
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="8dp"
                android:text="Готово к работе."
                android:textColor="@color/ink_soft"
                android:textIsSelectable="true"
                android:textSize="13sp" />
        </LinearLayout>
    </LinearLayout>
</ScrollView>
'''

FILES["app/src/main/java/com/respawn/station/PlistParser.kt"] = r'''package com.respawn.station

import java.nio.charset.Charset

/** Минимальный парсер Info.plist: бинарный (bplist00) и XML форматы. Возвращает только строковые значения верхнего уровня. */
object PlistParser {

    fun parse(data: ByteArray): Map<String, String> {
        return try {
            if (data.size > 8 && String(data, 0, 8, Charsets.US_ASCII) == "bplist00") parseBinary(data)
            else parseXml(String(data, Charsets.UTF_8))
        } catch (e: Exception) {
            emptyMap()
        }
    }

    private fun parseXml(xml: String): Map<String, String> {
        val out = LinkedHashMap<String, String>()
        val re = Regex("<key>(.*?)</key>\\s*<string>(.*?)</string>", RegexOption.DOT_MATCHES_ALL)
        for (m in re.findAll(xml)) out[m.groupValues[1].trim()] = m.groupValues[2].trim()
        return out
    }

    private fun parseBinary(d: ByteArray): Map<String, String> {
        val t = d.size - 32
        val offSize = d[t + 6].toInt() and 0xFF
        val refSize = d[t + 7].toInt() and 0xFF
        val numObjs = readInt(d, t + 8, 8).toInt()
        val top = readInt(d, t + 16, 8).toInt()
        val tableOff = readInt(d, t + 24, 8).toInt()

        fun offsetOf(i: Int) = readInt(d, tableOff + i * offSize, offSize).toInt()

        fun lenAt(pos: Int, nib: Int): Pair<Int, Int> {
            if (nib != 0xF) return Pair(nib, pos + 1)
            val b = d[pos + 1].toInt() and 0xFF
            val bytes = 1 shl (b and 0x0F)
            return Pair(readInt(d, pos + 2, bytes).toInt(), pos + 2 + bytes)
        }

        fun str(i: Int): String? {
            if (i >= numObjs) return null
            val p = offsetOf(i)
            val marker = d[p].toInt() and 0xFF
            val type = marker shr 4
            val (len, start) = lenAt(p, marker and 0x0F)
            return when (type) {
                0x5 -> String(d, start, len, Charsets.US_ASCII)
                0x6 -> String(d, start, len * 2, Charset.forName("UTF-16BE"))
                else -> null
            }
        }

        val tp = offsetOf(top)
        val tm = d[tp].toInt() and 0xFF
        if ((tm shr 4) != 0xD) return emptyMap()
        val (count, start) = lenAt(tp, tm and 0x0F)
        val out = LinkedHashMap<String, String>()
        for (i in 0 until count) {
            val k = readInt(d, start + i * refSize, refSize).toInt()
            val v = readInt(d, start + (count + i) * refSize, refSize).toInt()
            val key = str(k) ?: continue
            val value = str(v) ?: continue
            out[key] = value
        }
        return out
    }

    private fun readInt(d: ByteArray, pos: Int, size: Int): Long {
        var r = 0L
        for (i in 0 until size) r = (r shl 8) or (d[pos + i].toLong() and 0xFF)
        return r
    }
}
'''

FILES["app/src/main/java/com/respawn/station/MainActivity.kt"] = r'''package com.respawn.station

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageManager
import android.hardware.usb.UsbConstants
import android.hardware.usb.UsbDevice
import android.hardware.usb.UsbManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.OpenableColumns
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import androidx.lifecycle.lifecycleScope
import com.respawn.station.databinding.ActivityMainBinding
import dadb.AdbKeyPair
import dadb.Dadb
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.zip.ZipInputStream

class MainActivity : AppCompatActivity() {

    private lateinit var binding: ActivityMainBinding
    private lateinit var usbManager: UsbManager
    private var currentDevice: UsbDevice? = null
    private var notifId = 100
    private var ratioApplied = false

    companion object {
        private const val ACTION_USB_PERMISSION = "com.respawn.station.USB_PERMISSION"
        private const val CHANNEL_ID = "respawn_station"
        private const val APPLE_VENDOR_ID = 0x05ac
    }

    private val ipaPicker = registerForActivityResult(ActivityResultContracts.OpenDocument()) { uri ->
        if (uri != null) handleIpa(uri) else log("Выбор .IPA отменён.")
    }

    private val usbReceiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            when (intent.action) {
                ACTION_USB_PERMISSION -> {
                    val device = getDeviceExtra(intent)
                    val granted = intent.getBooleanExtra(UsbManager.EXTRA_PERMISSION_GRANTED, false)
                    if (granted && device != null) {
                        showDevice(device)
                        log("Доступ к USB получен.")
                    } else {
                        binding.tvStatus.text = getString(R.string.usb_denied)
                        log("Пользователь отклонил доступ к USB.")
                    }
                }
                UsbManager.ACTION_USB_DEVICE_ATTACHED -> {
                    log("USB-устройство подключено.")
                    scanDevices()
                }
                UsbManager.ACTION_USB_DEVICE_DETACHED -> {
                    log("USB-устройство отключено.")
                    clearDevice()
                }
            }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        usbManager = getSystemService(Context.USB_SERVICE) as UsbManager
        createChannel()
        requestNotifPermission()

        val filter = IntentFilter().apply {
            addAction(ACTION_USB_PERMISSION)
            addAction(UsbManager.ACTION_USB_DEVICE_ATTACHED)
            addAction(UsbManager.ACTION_USB_DEVICE_DETACHED)
        }
        if (Build.VERSION.SDK_INT >= 33) {
            registerReceiver(usbReceiver, filter, Context.RECEIVER_NOT_EXPORTED)
        } else {
            registerReceiver(usbReceiver, filter)
        }

        binding.btnAnim.setOnClickListener { tweakAnimations() }
        binding.btnClean.setOnClickListener { tweakClean() }
        binding.btnRatio.setOnClickListener { tweakRatio() }
        binding.btnDiag.setOnClickListener { tweakDiagnostics() }
        binding.btnIpa.setOnClickListener { ipaPicker.launch(arrayOf("*/*")) }

        scanDevices()
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        if (intent.action == UsbManager.ACTION_USB_DEVICE_ATTACHED) scanDevices()
    }

    override fun onDestroy() {
        super.onDestroy()
        try { unregisterReceiver(usbReceiver) } catch (_: Exception) {}
    }

    @Suppress("DEPRECATION")
    private fun getDeviceExtra(intent: Intent): UsbDevice? =
        if (Build.VERSION.SDK_INT >= 33)
            intent.getParcelableExtra(UsbManager.EXTRA_DEVICE, UsbDevice::class.java)
        else intent.getParcelableExtra(UsbManager.EXTRA_DEVICE)

    // ---------- USB ----------

    private fun scanDevices() {
        val list = usbManager.deviceList
        if (list.isEmpty()) {
            clearDevice()
            return
        }
        val device = list.values.firstOrNull { it.vendorId == APPLE_VENDOR_ID } ?: list.values.first()
        if (usbManager.hasPermission(device)) {
            showDevice(device)
        } else {
            binding.tvStatus.text = getString(R.string.usb_wait)
            val flags = if (Build.VERSION.SDK_INT >= 31) PendingIntent.FLAG_MUTABLE else 0
            val pi = PendingIntent.getBroadcast(
                this, 0,
                Intent(ACTION_USB_PERMISSION).setPackage(packageName),
                flags
            )
            usbManager.requestPermission(device, pi)
        }
    }

    private fun showDevice(device: UsbDevice) {
        currentDevice = device
        val name = device.productName ?: device.deviceName
        binding.tvStatus.text = getString(R.string.usb_ok)
        binding.tvDevice.text = name
        binding.tvIds.text = "VendorID: %d (0x%04X)  |  ProductID: %d (0x%04X)".format(
            device.vendorId, device.vendorId, device.productId, device.productId
        )
        binding.statusBar.setBackgroundResource(R.drawable.bg_ok)
        val apple = device.vendorId == APPLE_VENDOR_ID
        binding.btnIpa.isEnabled = apple
        log("Устройство: $name [${device.vendorId}:${device.productId}], класс ${className(device.deviceClass)}" +
            if (apple) " — Apple, модуль IPA разблокирован." else "")
    }

    private fun clearDevice() {
        currentDevice = null
        binding.tvStatus.text = getString(R.string.usb_none)
        binding.tvDevice.text = "—"
        binding.tvIds.text = "VendorID: —  |  ProductID: —"
        binding.statusBar.setBackgroundResource(R.drawable.bg_status)
        binding.btnIpa.isEnabled = false
    }

    private fun className(c: Int) = when (c) {
        UsbConstants.USB_CLASS_MASS_STORAGE -> "Mass Storage"
        UsbConstants.USB_CLASS_HID -> "HID"
        UsbConstants.USB_CLASS_HUB -> "Hub"
        UsbConstants.USB_CLASS_AUDIO -> "Audio"
        UsbConstants.USB_CLASS_COMM -> "Communications"
        UsbConstants.USB_CLASS_VIDEO -> "Video"
        UsbConstants.USB_CLASS_PER_INTERFACE -> "Per-Interface"
        else -> "0x%02X".format(c)
    }

    // ---------- ADB (dadb) ----------

    private fun keyPair(): AdbKeyPair {
        val priv = File(filesDir, "adbkey")
        val pub = File(filesDir, "adbkey.pub")
        if (!priv.exists() || !pub.exists()) AdbKeyPair.generate(priv, pub)
        return AdbKeyPair.read(priv, pub)
    }

    /** Сначала Dadb.discover(), затем явный host:port из поля (по умолчанию 127.0.0.1:5555). */
    private fun connectAdb(): Dadb {
        val hostText = binding.etHost.text.toString().trim()
        if (hostText.isEmpty()) {
            try {
                Dadb.discover()?.let { return it }
            } catch (_: Throwable) {}
        }
        val host = if (hostText.contains(":")) hostText.substringBeforeLast(":") else hostText.ifEmpty { "127.0.0.1" }
        val port = if (hostText.contains(":")) hostText.substringAfterLast(":").toIntOrNull() ?: 5555 else 5555
        return Dadb.create(host, port, keyPair())
    }

    private fun runAdb(title: String, commands: List<String>, after: (() -> Unit)? = null) {
        log("ADB: $title — подключение…")
        lifecycleScope.launch {
            val report = withContext(Dispatchers.IO) {
                val sb = StringBuilder()
                try {
                    connectAdb().use { adb ->
                        for (cmd in commands) {
                            val r = adb.shell(cmd)
                            sb.append("$ ").append(cmd).append('\n')
                            val out = r.allOutput.trim()
                            sb.append(if (out.isEmpty()) "(пусто)" else out)
                            sb.append("\n[exit ").append(r.exitCode).append("]\n")
                        }
                    }
                    sb.toString().trim()
                } catch (e: Throwable) {
                    "ОШИБКА ADB: ${e.javaClass.simpleName}: ${e.message}\n" +
                        "Включите «Беспроводную отладку»/adb tcpip 5555 на целевом телефоне и укажите host:port."
                }
            }
            log(report)
            notifyUser(title, report.lines().lastOrNull() ?: "Готово")
            after?.invoke()
        }
    }

    // ---------- Твики ----------

    private fun tweakAnimations() {
        runAdb(
            "Ускорение анимаций",
            listOf(
                "settings put global window_animation_scale 0.5",
                "settings put global transition_animation_scale 0.5",
                "settings put global animator_duration_scale 0.5",
                "settings get global window_animation_scale"
            )
        )
    }

    private fun tweakClean() {
        val pkg = binding.etPackage.text.toString().trim()
        if (pkg.isEmpty() || !Regex("^[A-Za-z][A-Za-z0-9_]*(\\.[A-Za-z0-9_]+)+$").matches(pkg)) {
            toast("Введите корректное имя пакета")
            log("Очистка: некорректное имя пакета «$pkg».")
            return
        }
        runAdb("Очистка мусора", listOf("pm uninstall -k --user 0 $pkg"))
    }

    private fun tweakRatio() {
        val cmd = if (!ratioApplied) "wm size 720x960" else "wm size reset"
        runAdb("Экран 4:3", listOf(cmd, "wm size")) { ratioApplied = !ratioApplied }
    }

    private fun tweakDiagnostics() {
        val d = currentDevice
        if (d != null) {
            val sb = StringBuilder()
            sb.append("USB: ${d.deviceName} VID/PID ${d.vendorId}/${d.productId}, ")
            sb.append("класс ${className(d.deviceClass)}, интерфейсов ${d.interfaceCount}\n")
            sb.append("Производитель: ${d.manufacturerName ?: "н/д"}, продукт: ${d.productName ?: "н/д"}")
            log(sb.toString())
        }
        runAdb(
            "Диагностика",
            listOf(
                "getprop ro.product.model",
                "getprop ro.build.version.release",
                "getprop ro.build.version.sdk",
                "wm size",
                "dumpsys battery | grep -E 'level|status'"
            )
        )
    }

    // ---------- Apple / IPA ----------

    private fun handleIpa(uri: Uri) {
        lifecycleScope.launch {
            val report = withContext(Dispatchers.IO) {
                try {
                    var name = "unknown"
                    var size = -1L
                    contentResolver.query(uri, null, null, null, null)?.use { c ->
                        if (c.moveToFirst()) {
                            val ni = c.getColumnIndex(OpenableColumns.DISPLAY_NAME)
                            val si = c.getColumnIndex(OpenableColumns.SIZE)
                            if (ni >= 0) name = c.getString(ni) ?: name
                            if (si >= 0 && !c.isNull(si)) size = c.getLong(si)
                        }
                    }
                    if (!name.lowercase(Locale.ROOT).endsWith(".ipa")) {
                        return@withContext "Файл «$name» не является .ipa — выберите файл с расширением .ipa."
                    }
                    var plist: ByteArray? = null
                    contentResolver.openInputStream(uri)?.use { raw ->
                        ZipInputStream(raw.buffered()).use { zip ->
                            val re = Regex("^Payload/[^/]+\\.app/Info\\.plist$")
                            var e = zip.nextEntry
                            while (e != null) {
                                if (re.matches(e.name)) {
                                    plist = zip.readBytes()
                                    break
                                }
                                e = zip.nextEntry
                            }
                        }
                    }
                    val sizeText = if (size >= 0) "%.2f МБ (%d байт)".format(size / 1048576.0, size) else "н/д"
                    val p = plist ?: return@withContext "Файл: $name\nРазмер: $sizeText\nInfo.plist в Payload/*.app не найден."
                    val info = PlistParser.parse(p)
                    val title = info["CFBundleDisplayName"] ?: info["CFBundleName"] ?: "н/д"
                    val bundle = info["CFBundleIdentifier"] ?: "н/д"
                    val ver = info["CFBundleShortVersionString"] ?: "н/д"
                    "Файл: $name\nРазмер: $sizeText\nНазвание: $title\nBundle ID: $bundle\nВерсия: $ver\n" +
                        "IPA разобран и готов к передаче на устройство Apple."
                } catch (e: Throwable) {
                    "Ошибка чтения IPA: ${e.javaClass.simpleName}: ${e.message}"
                }
            }
            log(report)
            notifyUser("Модуль IPA", report.lines().firstOrNull() ?: "Готово")
        }
    }

    // ---------- Уведомления и лог ----------

    private fun createChannel() {
        if (Build.VERSION.SDK_INT >= 26) {
            val ch = NotificationChannel(CHANNEL_ID, "Respawn Station", NotificationManager.IMPORTANCE_DEFAULT)
            getSystemService(NotificationManager::class.java).createNotificationChannel(ch)
        }
    }

    private fun requestNotifPermission() {
        if (Build.VERSION.SDK_INT >= 33 &&
            ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS)
            != PackageManager.PERMISSION_GRANTED
        ) {
            ActivityCompat.requestPermissions(this, arrayOf(Manifest.permission.POST_NOTIFICATIONS), 1)
        }
    }

    private fun notifyUser(title: String, text: String) {
        toast(title)
        if (Build.VERSION.SDK_INT >= 33 &&
            ContextCompat.checkSelfPermission(this, Manifest.permission.POST_NOTIFICATIONS)
            != PackageManager.PERMISSION_GRANTED
        ) return
        val n = NotificationCompat.Builder(this, CHANNEL_ID)
            .setSmallIcon(android.R.drawable.stat_notify_more)
            .setContentTitle(title)
            .setContentText(text)
            .setStyle(NotificationCompat.BigTextStyle().bigText(text))
            .setAutoCancel(true)
            .build()
        try {
            NotificationManagerCompat.from(this).notify(notifId++, n)
        } catch (_: SecurityException) {}
    }

    private fun toast(s: String) = Toast.makeText(this, s, Toast.LENGTH_SHORT).show()

    private fun log(s: String) {
        val t = SimpleDateFormat("HH:mm:ss", Locale.getDefault()).format(Date())
        val old = binding.tvLog.text.toString()
        binding.tvLog.text = "[$t] $s\n" + old
    }
}
'''

FILES["README.md"] = r'''# Respawn Station 2.0

Станция твиков по USB OTG (Kotlin, Material Milk).

## Возможности
- Определение USB-устройства (VID/PID) с запросом прав.
- Реальные ADB shell-команды через dadb (анимации, pm uninstall, wm size, диагностика).
- Модуль Apple: при vendorId 0x05ac доступен выбор .ipa, чтение размера, названия и Bundle ID.

## ADB
dadb работает по TCP: включите «Беспроводную отладку» (или `adb tcpip 5555`) на целевом телефоне
и укажите host:port в приложении (пусто — Dadb.discover()).

## Сборка
Запушьте проект в GitHub — workflow `.github/workflows/build.yml` соберёт `app-debug.apk`
и положит его в Artifacts (вкладка Actions).

## Локально
    gradle wrapper --gradle-version 8.7
    ./gradlew assembleDebug
'''


def main():
    root = os.path.dirname(os.path.abspath(__file__))
    for path, content in FILES.items():
        full = os.path.join(root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        print("created:", path)
    print("\nГотово! Выполните: git init && git add . && git commit -m init && git push")
    print("APK появится в GitHub -> Actions -> Artifacts (app-debug.apk).")


if __name__ == "__main__":
    main()
