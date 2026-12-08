from p1 import FILES

FILES["app/src/main/res/layout/activity_main.xml"] = '''\x3c?xml version="1.0" encoding="utf-8"?>
\x3cScrollView xmlns:android="http://android.com" xmlns:app="http://android.com" android:layout_width="match_parent" android:layout_height="match_parent" android:background="@color/milk_bg" android:fillViewport="true">
    \x3cLinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="vertical" android:padding="18dp">
        \x3cTextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Respawn Station v3.0" android:textColor="@color/ink" android:textSize="24sp" android:textStyle="bold" />
        \x3cLinearLayout android:id="@+id/statusBar" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="12dp" android:background="@drawable/bg_status" android:orientation="vertical" android:padding="16dp">
            \x3cTextView android:id="@+id/tvStatus" android:layout_width="match_parent" android:layout_height="wrap_content" android:text="USB: не подключено" android:textColor="@color/ink" android:textSize="15sp" android:textStyle="bold" />
            \x3cTextView android:id="@+id/tvDevice" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="4dp" android:text="Подключите OTG-кабель" android:textColor="@color/ink_soft" android:textSize="13sp" />
        \x3c/LinearLayout>
        \x3cLinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="14dp" android:background="@drawable/bg_card" android:orientation="vertical" android:padding="14dp">
            \x3cTextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Android USB ADB" android:textColor="@color/ink" android:textStyle="bold" />
            \x3cEditText android:id="@+id/etPackage" android:layout_width="match_parent" android:layout_height="wrap_content" android:hint="Пакет (com.miui.analytics)" android:textColor="@color/ink" android:textSize="13sp" />
            \x3cLinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="6dp" android:orientation="horizontal">
                \x3ccom.google.android.material.button.MaterialButton android:id="@+id/btnAnim" android:layout_width="0dp" android:layout_height="52dp" android:layout_marginEnd="4dp" android:layout_weight="1" android:text="Анимации 0.5x" android:textAllCaps="false" android:textColor="@color/ink" app:backgroundTint="@color/pastel_green" app:cornerRadius="18dp" />
                \x3ccom.google.android.material.button.MaterialButton android:id="@+id/btnRatio" android:layout_width="0dp" android:layout_height="52dp" android:layout_marginStart="4dp" android:layout_weight="1" android:text="Экран 4:3" android:textAllCaps="false" android:textColor="@color/ink" app:backgroundTint="@color/pastel_yellow" app:cornerRadius="18dp" />
            \x3c/LinearLayout>
            \x3cLinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="6dp" android:orientation="horizontal">
                \x3ccom.google.android.material.button.MaterialButton android:id="@+id/btnClean" android:layout_width="0dp" android:layout_height="52dp" android:layout_marginEnd="4dp" android:layout_weight="1" android:text="Удалить пакет" android:textAllCaps="false" android:textColor="@color/ink" app:backgroundTint="@color/pastel_pink" app:cornerRadius="18dp" />
                \x3ccom.google.android.material.button.MaterialButton android:id="@+id/btnDiag" android:layout_width="0dp" android:layout_height="52dp" android:layout_marginStart="4dp" android:layout_weight="1" android:text="Диагностика" android:textAllCaps="false" android:textColor="@color/ink" app:backgroundTint="@color/pastel_green" app:cornerRadius="18dp" />
            \x3c/LinearLayout>
        \x3c/LinearLayout>
        \x3cLinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="14dp" android:background="@drawable/bg_card" android:orientation="vertical" android:padding="14dp">
            \x3cTextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Подпись iOS .IPA (zsign)" android:textColor="@color/ink" android:textStyle="bold" />
            \x3cEditText android:id="@+id/etP12Pass" android:layout_width="match_parent" android:layout_height="wrap_content" android:hint="Пароль от .p12" android:textColor="@color/ink" android:textSize="13sp" />
            \x3cLinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="6dp" android:orientation="horizontal">
                \x3ccom.google.android.material.button.MaterialButton android:id="@+id/btnP12" android:layout_width="0dp" android:layout_height="50dp" android:layout_marginEnd="4dp" android:layout_weight="1" android:text="1. Файл .p12" android:textAllCaps="false" android:textColor="@color/ink" app:backgroundTint="@color/pastel_yellow" app:cornerRadius="18dp" />
                \x3ccom.google.android.material.button.MaterialButton android:id="@+id/btnProv" android:layout_width="0dp" android:layout_height="50dp" android:layout_marginStart="4dp" android:layout_weight="1" android:text="2. Файл .prov" android:textAllCaps="false" android:textColor="@color/ink" app:backgroundTint="@color/pastel_yellow" app:cornerRadius="18dp" />
            \x3c/LinearLayout>
            \x3ccom.google.android.material.button.MaterialButton android:id="@+id/btnSignIpa" android:layout_width="match_parent" android:layout_height="56dp" android:layout_marginTop="6dp" android:text="3. Выбрать и подписать .IPA" android:textAllCaps="false" android:textColor="@color/ink" app:backgroundTint="@color/pastel_pink" app:cornerRadius="20dp" />
        \x3c/LinearLayout>
        \x3cTextView android:id="@+id/tvLog" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="14dp" android:background="@drawable/bg_card" android:padding="14dp" android:text="Станция v3.0 готова." android:textColor="@color/ink_soft" android:textIsSelectable="true" android:textSize="12sp" />
    \x3c/LinearLayout>
\x3c/ScrollView>'''

FILES["app/src/main/java/com/respawn/station/UsbAdbTransport.kt"] = '''package com.respawn.station
import android.hardware.usb.*
import okio.*
import java.io.IOException

class UsbAdbTransport(private val conn: UsbDeviceConnection, private val intf: UsbInterface, private val epIn: UsbEndpoint, private val epOut: UsbEndpoint) {
    val source: Source = object : Source {
        private val buf = ByteArray(16384)
        private val pending = Buffer()
        override fun read(sink: Buffer, byteCount: Long): Long {
            if (pending.size == 0L) {
                val n = conn.bulkTransfer(epIn, buf, buf.size, 5000)
                if (n \x3c 0) throw IOException("USB read error ($n)")
                if (n == 0) return 0L
                pending.write(buf, 0, n)
            }
            return pending.read(sink, minOf(byteCount, pending.size))
        }
        override fun timeout(): Timeout = Timeout.NONE
        override fun close() {}
    }
    val sink: Sink = object : Sink {
        override fun write(source: Buffer, byteCount: Long) {
            var rem = byteCount
            while (rem > 0L) {
                val chunk = minOf(rem, epOut.maxPacketSize.toLong()).toInt()
                val bytes = source.readByteArray(chunk.toLong())
                val sent = conn.bulkTransfer(epOut, bytes, bytes.size, 5000)
                if (sent \x3c 0) throw IOException("USB write error ($sent)")
                rem -= sent
            }
        }
        override fun flush() {}
        override fun timeout(): Timeout = Timeout.NONE
        override fun close() {}
    }
    fun close() { try { conn.releaseInterface(intf); conn.close() } catch (_: Exception) {} }
    companion object {
        fun open(usbManager: UsbManager, device: UsbDevice): UsbAdbTransport? {
            for (i in 0 until device.interfaceCount) {
                val intf = device.getInterface(i)
                if (intf.interfaceClass == 0xFF && intf.interfaceSubclass == 0x42 && intf.interfaceProtocol == 0x01) {
                    var epIn: UsbEndpoint? = null; var epOut: UsbEndpoint? = null
                    for (e in 0 until intf.endpointCount) {
                        val ep = intf.getEndpoint(e)
                        if (ep.type == UsbConstants.USB_ENDPOINT_XFER_BULK) {
                            if (ep.direction == UsbConstants.USB_DIR_IN) epIn = ep else epOut = ep
                        }
                    }
                    if (epIn != null && epOut != null) {
                        val conn = usbManager.openDevice(device) ?: return null
                        if (!conn.claimInterface(intf, true)) { conn.close(); return null }
                        return UsbAdbTransport(conn, intf, epIn, epOut)
                    }
                }
            }
            return null
        }
    }
}'''
