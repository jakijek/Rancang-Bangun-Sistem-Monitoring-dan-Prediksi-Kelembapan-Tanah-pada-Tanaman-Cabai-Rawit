# Menjalankan PlantIQ untuk Android

Untuk artefak internal `arm64-v8a`, origin HTTPS, dan pemeriksaan USB/LAN pada HP, gunakan [panduan pengujian fisik Phase 08A](ANDROID_PHYSICAL_TEST_GUIDE.md).

Setelah backup, jalankan migrasi 0006 sebelum menghubungkan Virtual ESP32 dan aplikasi Android.

PlantIQ menggunakan Expo SDK 54, React Native 0.81 dan Android application ID `com.plantiq.app`. Versi Phase 07 adalah `0.7.0` dengan version code `7`. Native project hasil prebuild, APK dan material signing disimpan di luar Git.

## Backend pengembangan

Gunakan database SIMULATION tersendiri. Pilih path uji secara eksplisit sebelum menjalankan migrasi. Buat akun dan perangkat Virtual ESP32 menggunakan langkah provisioning yang sudah digunakan pada Phase 01 dan 02. Jalankan API pada port 8000 agar dapat dijangkau lewat `10.0.2.2` pada emulator Android.

```powershell
$env:APP_MODE = 'SIMULATION'
$env:APP_ENV = 'development'
$env:PYTHONPATH = 'apps/backend'
$env:DATABASE_URL = 'sqlite:///./data/simulation/android-dev.sqlite3'
.\.venv\Scripts\python.exe -B -m plantiq_api.manage migrate
.\.venv\Scripts\python.exe -B -m plantiq_api.manage create-user --username android-dev --display-name PlantIQ
.\.venv\Scripts\python.exe -B -m uvicorn plantiq_api.main:app --app-dir apps/backend --host 127.0.0.1 --port 8000
```

Masukkan kata sandi pada prompt CLI. Buat tanaman dan perangkat melalui provisioning lama. Hubungkan simulator pada backend dan tanaman yang sama.

## Build development dan pemasangan

Siapkan Node.js ≥22, JDK 21 lengkap dengan `javac` dan `jlink`, serta Android SDK 36. Pada pengujian Windows dipakai Node 24.14.1, Gradle 8.14.3 dan emulator Android API 36. `npm ci` menjalankan postinstall untuk kompatibilitas aset Metro SDK 54 dengan parser image-size yang ditambal. Set `JAVA_HOME` di shell Gradle. Dalam uji Java 24, Prefab pada AGP 8.11 memperlakukan peringatan native-access sebagai kegagalan CMake. [Catatan perbaikan upstream Android Gradle Plugin](https://android.googlesource.com/platform/tools/base/+/3bd49f6c73792e02c916589453c342fb1ddc691f)

```powershell
Set-Location apps/mobile
npm ci
npm run typecheck
npm test
$env:ANDROID_HOME = "$env:LOCALAPPDATA/Android/Sdk"
$env:EXPO_PUBLIC_API_BASE_URL = 'http://10.0.2.2:8000'
npm exec -- expo prebuild --platform android --no-install
Push-Location android
$gradleArgs = @(':app:assembleDebug', '-Pandroid.builder.sdkDownload=false', '--console=plain')
.\gradlew.bat @gradleArgs
Pop-Location
$adb = "$env:ANDROID_HOME/platform-tools/adb.exe"
& $adb devices -l
$serial = 'emulator-5554'
& $adb -s $serial install android/app/build/outputs/apk/debug/app-debug.apk
& $adb -s $serial reverse tcp:8081 tcp:8081
npm start -- --localhost
```

Buka aplikasi development PlantIQ di emulator dan pilih URL Metro `http://127.0.0.1:8081`. Untuk perangkat fisik dengan USB debugging, jalankan `adb reverse tcp:8000 tcp:8000` dan gunakan `http://127.0.0.1:8000` pada Metro. HTTP lokal menggunakan manifest debug Expo dan origin lokal yang diizinkan oleh client. Manifest utama menolak cleartext dan client release menerima origin HTTPS dengan sertifikat valid.

Untuk APK internal dengan JavaScript terbundel, set `NODE_ENV=production` dan `EXPO_PUBLIC_API_BASE_URL` ke origin HTTPS yang diotorisasi sebelum menjalankan `gradlew.bat :app:assembleRelease`. APK lokal berada di `android/app/build/outputs/apk/release/app-release.apk`. Pastikan package ID, signature dan konfigurasi signing sebelum memasang. Development APK dan APK standalone diuji terpisah dengan backend tetap berjalan. [Status artefak Phase 08](reports/PHASE_08_ACCEPTANCE_REPORT.md#9-apk-artifact)

Fixture Phase 08 memakai Uvicorn HTTPS di loopback host port 8443 dan `adb reverse tcp:8443 tcp:8443`. Sertifikat fixture memuat SAN localhost. Trust anchor publik hanya dipasang pada domain `localhost` di manifest build internal, dengan `includeSubdomains="false"` dan cleartext tetap ditolak. Konfigurasi manifest tersebut dipulihkan sesudah build. APK eksperimen ini membutuhkan origin dan trust setup tersebut. Untuk penggunaan lain, bangun ulang dengan HTTPS yang dapat dijangkau perangkat.

SDK 54 secara default meminta NDK 27.1.12297006. Jika mesin pengembangan memakai NDK yang sudah terpasang dan kompatibel, set `PLANTIQ_ANDROID_NDK_VERSION` sebelum prebuild. Untuk membatasi build emulator ke satu ABI, tambahkan `'-PreactNativeArchitectures=x86_64'` pada array argumen Gradle.

### Runtime Gradle dan compiler terpisah

Jika menggunakan JBR 21 IntelliJ tanpa `jlink`, jalankan Gradle dengan JBR 21 dan pilih JDK 24 yang sudah terpasang untuk toolchain compiler. Pendekatan ini menjaga proses Prefab tetap berjalan pada Java 21. Simpan init script berikut di lokasi lokal dan tambahkan `'-I', <path-init-script>` ke array argumen Gradle.

```groovy
import org.gradle.api.plugins.JavaPluginExtension
import org.gradle.jvm.toolchain.JavaLanguageVersion

gradle.beforeProject { project ->
  ['com.android.application', 'com.android.library'].each { plugin ->
    project.pluginManager.withPlugin(plugin) {
      def javaExtension = project.extensions.getByType(JavaPluginExtension)
      javaExtension.toolchain.languageVersion.set(JavaLanguageVersion.of(24))
    }
  }
}
```

Pada workstation pengujian, `JAVA_HOME` diarahkan ke `C:/Program Files/JetBrains/IntelliJ IDEA Community Edition 2025.1/jbr`. Properti Gradle `-Porg.gradle.java.installations.paths=C:/Program Files/Java/jdk-24` menunjuk compiler dan `-Porg.gradle.java.installations.auto-download=false` memakai instalasi yang tersedia.

## Pemeriksaan manual

1. Masuk dengan akun uji dan bandingkan tiga parameter, waktu WIB, mode dan tanaman dengan API.
2. Pindah ke Data, pilih parameter dan rentang, ketuk grafik, lalu bagikan CSV SIMULASI.
3. Lihat prediksi +30 menit dan status rekomendasi. Catat penyiraman manual dan verifikasi status setelah pembacaan berikutnya.
4. Uji pembaruan ambang dua arah dengan website, termasuk konflik versi.
5. Periksa binding Telegram, feed aplikasi, serta izin Android. Prosedur pengiriman remote berada di [Panduan push](PUSH_NOTIFICATION_SETUP.md).
6. Verifikasi sesi saat aplikasi dibuka kembali, lalu logout. Catat jenis build, perangkat, versi Android, ukuran layar dan perilaku yang diamati.
