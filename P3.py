import os
from p2 import FILES

FILES["app/src/main/java/com/respawn/station/MainActivity.kt"] = '''package com.respawn.station
import android.app.PendingIntent
import android.content.*
import android.hardware.usb.*
import android.net.Uri
import android.os.*
import android.provider.MediaStore
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.respawn.station.databinding.ActivityMainBinding
import dadb.*
import kotlinx.coroutines.*
import java.io.File
import java.text.SimpleDateFormat
import java.util.*

class MainActivity : AppCompatActivity() {
    private lateinit var binding: ActivityMainBinding
    private lateinit var usbManager: UsbManager
    private var currentDevice: UsbDevice? = null
    private var ratioApplied = false
    private var p12File: File? = null
    private var provFile: File? = null

    private val pickP12 = registerForActivityResult(ActivityResultContracts.OpenDocument()) { u -> if (u != null) { p12File = copyUri(u, "cert.p12"); binding.btnP12.text = "✓ .p12"; log("Загружен .p12") } }
    private val pickProv = registerForActivityResult(ActivityResultContracts.OpenDocument()) { u -> if (u != null) { provFile = copyUri(u, "profile.mobileprovision"); binding.btnProv.text = "✓ .prov"; log("Загружен .prov") } }
    private val pickIpa = registerForActivityResult(ActivityResultContracts.OpenDocument()) { u -> if (u != null) signIpa(u) }

    private val usbReceiver = object : BroadcastReceiver() {
        override fun onReceive(c: Context, i: Intent) {
            when (i.action) {
                "com.respawn.station.USB_PERMISSION" -> {
                    val d = if (Build.VERSION.SDK_INT >= 33) i.getParcelableExtra(UsbManager.EXTRA_DEVICE, UsbDevice::class.java) else @Suppress("DEPRECATION") i.getParcelableExtra(UsbManager.EXTRA_DEVICE)
                    if (i.getBooleanExtra(UsbManager.EXTRA_PERMISSION_GRANTED, false) && d != null) showDevice(d)
                }
                UsbManager.ACTION_USB_DEVICE_ATTACHED -> scanDevices()
                UsbManager.ACTION_USB_DEVICE_DETACHED -> clearDevice()
            }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)
        usbManager = getSystemService(Context.USB_SERVICE) as UsbManager

        File(filesDir, "cert.p12").takeIf { it.exists() }?.let { p12File = it; binding.btnP12.text = "✓ .p12" }
        File(filesDir, "profile.mobileprovision").takeIf { it.exists() }?.let { provFile = it; binding.btnProv.text = "✓ .prov" }

        val prefs = getSharedPreferences("station", Context.MODE_PRIVATE)
        binding.etP12Pass.setText(prefs.getString("pass", ""))

        val filter = IntentFilter().apply { addAction("com.respawn.station.USB_PERMISSION"); addAction(UsbManager.ACTION_USB_DEVICE_ATTACHED); addAction(UsbManager.ACTION_USB_DEVICE_DETACHED) }
        if (Build.VERSION.SDK_INT >= 33) registerReceiver(usbReceiver, filter, Context.RECEIVER_NOT_EXPORTED) else registerReceiver(usbReceiver, filter)

        binding.btnAnim.setOnClickListener { runAdb("Анимации 0.5x", listOf("settings put global window_animation_scale 0.5", "settings put global transition_animation_scale 0.5")) }
        binding.btnRatio.setOnClickListener { val c = if (!ratioApplied) "wm size 720x960" else "wm size reset"; runAdb("Экран 4:3", listOf(c, "wm size")) { ratioApplied = !ratioApplied } }
        binding.btnClean.setOnClickListener { val p = binding.etPackage.text.toString().trim(); if (p.isEmpty()) toast("Введи пакет") else runAdb("Удаление $p", listOf("pm uninstall -k --user 0 $p")) }
        binding.btnDiag.setOnClickListener { runAdb("Диагностика", listOf("getprop ro.product.model", "getprop ro.build.version.release", "wm size")) }

        binding.btnP12.setOnClickListener { pickP12.launch(arrayOf("*/*")) }
        binding.btnProv.setOnClickListener { pickProv.launch(arrayOf("*/*")) }
        binding.btnSignIpa.setOnClickListener {
            prefs.edit().putString("pass", binding.etP12Pass.text.toString()).apply()
            if (p12File == null || provFile == null) toast("Сначала выбери .p12 и .prov") else pickIpa.launch(arrayOf("*/*"))
        }
        scanDevices()
    }

    override fun onDestroy() { super.onDestroy(); try { unregisterReceiver(usbReceiver) } catch (_: Exception) {} }

    private fun scanDevices() {
        val d = usbManager.deviceList.values.firstOrNull() ?: return clearDevice()
        if (usbManager.hasPermission(d)) showDevice(d)
        else usbManager.requestPermission(d, PendingIntent.getBroadcast(this, 0, Intent("com.respawn.station.USB_PERMISSION").setPackage(packageName), if (Build.VERSION.SDK_INT >= 31) PendingIntent.FLAG_MUTABLE else 0))
    }

    private fun showDevice(d: UsbDevice) {
        currentDevice = d
        binding.tvStatus.text = if (d.vendorId == 0x05ac) "USB: Подключён iPhone" else "USB: Подключён Android"
        binding.tvDevice.text = "${d.productName ?: "Устройство"} [${d.vendorId}:${d.productId}]"
        binding.statusBar.setBackgroundResource(R.drawable.bg_ok)
    }

    private fun clearDevice() {
        currentDevice = null
        binding.tvStatus.text = "USB: не подключено"
        binding.tvDevice.text = "Подключите OTG-кабель"
        binding.statusBar.setBackgroundResource(R.drawable.bg_status)
    }

    private fun runAdb(title: String, cmds: List<String>, ok: (() -> Unit)? = null) {
        val d = currentDevice ?: return log("[!] Подключи Android по OTG!")
        if (d.vendorId == 0x05ac) return log("[!] Для iPhone используй блок подписи IPA ниже.")
        log("USB ADB: $title…")
        lifecycleScope.launch {
            val res = withContext(Dispatchers.IO) {
                val tr = UsbAdbTransport.open(usbManager, d) ?: return@withContext "Ошибка: включи Отладку по USB на втором телефоне."
                try {
                    val priv = File(filesDir, "adbkey"); val pub = File(filesDir, "adbkey.pub")
                    if (!priv.exists()) AdbKeyPair.generate(priv, pub)
                    Dadb.create(tr.source, tr.sink, AdbKeyPair.read(priv, pub)).use { adb -> cmds.joinToString("\n") { "$ $it\n${adb.shell(it).allOutput.trim().ifEmpty { "OK" }}" } }
                } catch (e: Exception) { "Ошибка ADB: ${e.message}" } finally { tr.close() }
            }
            log(res); if (!res.startsWith("Ошибка")) ok?.invoke()
        }
    }

    private fun signIpa(uri: Uri) {
        val c = p12File ?: return; val p = provFile ?: return
        val pass = binding.etP12Pass.text.toString()
        log("Подпись IPA через zsign…")
        lifecycleScope.launch {
            val res = withContext(Dispatchers.IO) {
                try {
                    val bin = File(applicationInfo.nativeLibraryDir, "libzsign.so")
                    if (!bin.exists() || bin.length() \x3c 1000) return@withContext "Ошибка: бинарник zsign не загружен."
                    val inF = copyUri(uri, "in.ipa") ?: return@withContext "Ошибка чтения IPA"
                    val outF = File(cacheDir, "out.ipa").apply { delete() }
                    val proc = ProcessBuilder(bin.absolutePath, "-k", c.absolutePath, "-p", pass, "-m", p.absolutePath, "-o", outF.absolutePath, inF.absolutePath).redirectErrorStream(true).start()
                    val out = proc.inputStream.bufferedReader().readText()
                    if (proc.waitFor() == 0 && outF.exists()) "Готово! Сохранено в Загрузки: ${saveDownloads(outF, "Signed_${System.currentTimeMillis()}.ipa")}\n$out"
                    else "Ошибка zsign:\n$out"
                } catch (e: Exception) { "Сбой: ${e.message}" }
            }
            log(res)
        }
    }

    private fun copyUri(u: Uri, name: String): File? = try { File(filesDir, name).also { f -> contentResolver.openInputStream(u)?.use { i -> f.outputStream().use { i.copyTo(it) } } } } catch (_: Exception) { null }

    private fun saveDownloads(f: File, name: String): String {
        if (Build.VERSION.SDK_INT >= 29) {
            val v = ContentValues().apply { put(MediaStore.Downloads.DISPLAY_NAME, name); put(MediaStore.Downloads.MIME_TYPE, "application/octet-stream") }
            contentResolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v)?.let { u -> contentResolver.openOutputStream(u)?.use { o -> f.inputStream().use { it.copyTo(o) } }; return name }
        }
        return File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS), name).also { f.copyTo(it, true) }.name
    }

    private fun toast(s: String) = Toast.makeText(this, s, Toast.LENGTH_SHORT).show()
    private fun log(s: String) { binding.tvLog.text = "[${SimpleDateFormat("HH:mm:ss", Locale.getDefault()).format(Date())}] $s\n" + binding.tvLog.text.toString() }
}'''

for path, content in FILES.items():
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f: f.write(content)
print("Done v3.0!")
