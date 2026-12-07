```python
#!/usr/bin/env python3
# setup.py — генератор проекта Respawn Station (Kotlin, Android) + GitHub Actions
import os, stat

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
        versionCode = 1
        versionName = "1.0"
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
}

dependencies {
    implementation("androidx.core:core-ktx:1.12.0")
    implementation("androidx.appcompat:appcompat:1.6.1")
    implementation("com.google.android.material:material:1.11.0")
}
'''

FILES["app/proguard-rules.pro"] = "# Respawn Station proguard rules\n"

FILES["app/src/main/AndroidManifest.xml"] = r'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">

    <uses-feature
        android:name="android.hardware.usb.host"
        android:required="true" />

    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />

    <application
        android:allowBackup="true"
        android:label="@string/app_name"
        android:icon="@mipmap/ic_launcher"
        android:roundIcon="@mipmap/ic_launcher"
        android:supportsRtl="true"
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
    <string name="subtitle">Станция твиков по USB OTG</string>
    <string name="usb_none">USB: устройство не подключено</string>
    <string name="usb_wait">USB: ожидание разрешения…</string>
    <string name="usb_denied">USB: доступ запрещён</string>
    <string name="usb_ok">USB: подключено</string>
    <string name="btn_anim">Ускорить анимации</string>
    <string name="btn_clean">Очистка мусора</string>
    <string name="btn_ratio">Экран 4:3</string>
    <string name="btn_diag">Диагностика</string>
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
            app:cornerRadius="28dp"
            xmlns:app="http://schemas.android.com/apk/res-auto" />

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
            app:cornerRadius="28dp"
            xmlns:app="http://schemas.android.com/apk/res-auto" />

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
            app:cornerRadius="28dp"
            xmlns:app="http://schemas.android.com/apk/res-auto" />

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
            app:cornerRadius="28dp"
            xmlns:app="http://schemas.android.com/apk/res-auto" />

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
                android:textSize="13sp" />
        </LinearLayout>
    </LinearLayout>
</ScrollView>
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
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.util.DisplayMetrics
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import com.respawn.station.databinding.ActivityMainBinding
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class MainActivity : AppCompatActivity() {

    private lateinit var binding: ActivityMainBinding
    private lateinit var usbManager: UsbManager
    private var currentDevice: UsbDevice? = null
    private var notifId = 100

    companion object {
        private const val ACTION_USB_PERMISSION = "com.respawn.station.USB_PERMISSION"
        private const val CHANNEL_ID = "respawn_station"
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
        } else if (Build.VERSION.SDK_INT >= 26) {
            registerReceiver(usbReceiver, filter)
        } else {
            registerReceiver(usbReceiver, filter)
        }

        binding.btnAnim.setOnClickListener { tweakAnimations() }
        binding.btnClean.setOnClickListener { tweakClean() }
        binding.btnRatio.setOnClickListener { tweakRatio() }
        binding.btnDiag.setOnClickListener { tweakDiagnostics() }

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

    private fun scanDevices() {
        val list = usbManager.deviceList
        if (list.isEmpty()) {
            clearDevice()
            return
        }
        val device = list.values.first()
        if (usbManager.hasPermission(device)) {
            showDevice(device)
        } else {
            binding.tvStatus.text = getString(R.string.usb_wait)
            val flags = if (Build.VERSION.SDK_INT >= 31)
                PendingIntent.FLAG_MUTABLE else 0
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
        val name = (if (Build.VERSION.SDK_INT >= 21) device.productName else null)
            ?: device.deviceName
        binding.tvStatus.text = getString(R.string.usb_ok)
        binding.tvDevice.text = name
        binding.tvIds.text = "VendorID: %d (0x%04X)  |  ProductID: %d (0x%04X)".format(
            device.vendorId, device.vendorId, device.productId, device.productId
        )
        binding.statusBar.setBackgroundResource(R.drawable.bg_card)
        binding.statusBar.background = ContextCompat.getDrawable(this, R.drawable.bg_card)?.mutate()?.apply {
            setTint(ContextCompat.getColor(this@MainActivity, R.color.pastel_green))
        }
        log("Устройство: $name [${device.vendorId}:${device.productId}], класс ${className(device.deviceClass)}")
    }

    private fun clearDevice() {
        currentDevice = null
        binding.tvStatus.text = getString(R.string.usb_none)
        binding.tvDevice.text = "—"
        binding.tvIds.text = "VendorID: —  |  ProductID: —"
        binding.statusBar.setBackgroundResource(R.drawable.bg_status)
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

    // ---------- Твики ----------

    private fun requireDevice(): Boolean {
        if (currentDevice == null) {
            toast("Сначала подключите USB-устройство")
            log("Действие отклонено: нет USB-устройства.")
            return false
        }
        return true
    }

    private fun tweakAnimations() {
        if (!requireDevice()) return
        val msg: String
        if (canWriteGlobal()) {
            try {
                Settings.Global.putFloat(contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 0.5f)
                Settings.Global.putFloat(contentResolver, Settings.Global.TRANSITION_ANIMATION_SCALE, 0.5f)
                Settings.Global.putFloat(contentResolver, Settings.Global.WINDOW_ANIMATION_SCALE, 0.5f)
                msg = "Анимации ускорены до 0.5x"
            } catch (e: Exception) {
                notifyUser("Ускорение анимаций", "Не удалось применить: ${e.message}")
                log("Ошибка анимаций: ${e.message}")
                return
            }
        } else {
            msg = "Нужно разрешение WRITE_SECURE_SETTINGS. Выдайте через ADB: " +
                "adb shell pm grant $packageName android.permission.WRITE_SECURE_SETTINGS"
        }
        notifyUser("Ускорение анимаций", msg)
        log(msg)
    }

    private fun tweakClean() {
        if (!requireDevice()) return
        var freed = 0L
        try {
            freed += deleteRecursive(cacheDir, false)
            externalCacheDir?.let { freed += deleteRecursive(it, false) }
        } catch (e: Exception) {
            log("Ошибка очистки: ${e.message}")
        }
        val msg = "Очищен кэш приложения: %.2f МБ".format(freed / 1024.0 / 1024.0)
        notifyUser("Очистка мусора", msg)
        log(msg)
    }

    private fun deleteRecursive(f: java.io.File, deleteSelf: Boolean): Long {
        var size = 0L
        if (f.isDirectory) {
            f.listFiles()?.forEach { size += deleteRecursive(it, true) }
        } else {
            size += f.length()
        }
        if (deleteSelf) f.delete()
        return size
    }

    private fun tweakRatio() {
        if (!requireDevice()) return
        val dm = DisplayMetrics()
        @Suppress("DEPRECATION")
        windowManager.defaultDisplay.getRealMetrics(dm)
        val w = minOf(dm.widthPixels, dm.heightPixels)
        val h = maxOf(dm.widthPixels, dm.heightPixels)
        val targetH = w * 4 / 3
        val cmd = "adb shell wm size ${w}x$targetH"
        val msg = "Экран 4:3: для применения выполните через ADB: $cmd " +
            "(сброс: adb shell wm size reset). Текущее: ${w}x$h"
        notifyUser("Экран 4:3", msg)
        log(msg)
    }

    private fun tweakDiagnostics() {
        if (!requireDevice()) return
        val d = currentDevice!!
        val sb = StringBuilder()
        sb.append("Устройство: ").append(d.deviceName).append('\n')
        sb.append("VID/PID: ${d.vendorId}/${d.productId}\n")
        sb.append("Класс: ${className(d.deviceClass)}, подкласс ${d.deviceSubclass}, протокол ${d.deviceProtocol}\n")
        sb.append("Интерфейсов: ${d.interfaceCount}\n")
        for (i in 0 until d.interfaceCount) {
            val itf = d.getInterface(i)
            sb.append("  #${itf.id}: класс ${className(itf.interfaceClass)}, эндпоинтов ${itf.endpointCount}\n")
        }
        if (Build.VERSION.SDK_INT >= 21) {
            sb.append("Производитель: ${d.manufacturerName ?: "н/д"}\n")
            sb.append("Продукт: ${d.productName ?: "н/д"}\n")
        }
        notifyUser("Диагностика", "Устройство ${d.vendorId}:${d.productId}, интерфейсов: ${d.interfaceCount}")
        log(sb.toString().trim())
    }

    private fun canWriteGlobal(): Boolean =
        checkSelfPermission(Manifest.permission.WRITE_SECURE_SETTINGS) == PackageManager.PERMISSION_GRANTED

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

FILES["README.md"] = r'''# Respawn Station

Станция твиков по USB OTG (Kotlin, Material Milk).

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
```
