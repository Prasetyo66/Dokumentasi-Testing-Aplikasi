# HASIL PENGUJIAN OTOMATIS (AUTOMATED BLACK-BOX TESTING)

**Objek uji:** Portal Layanan Terpadu Balai Penilaian Kompetensi — https://www.balaipensi.my.id
**Metode:** Automated black-box testing pada lapisan antarmuka web dengan Selenium WebDriver (Python)
**Acuan standar:** ISO/IEC 25002:2024 — *Systems and software engineering — Systems and software Quality Requirements and Evaluation (SQuaRE) — Quality model overview and usage*
**Tanggal eksekusi:** 8 Desember 2026
**Alat:** Python 3.13.7, Selenium 4.54.0, Microsoft Edge 158.0.4370.61 (headless), msedgedriver 158.0.4370.61

---

## 1. Ringkasan Pengujian

| No | Fitur | Skrip | Kasus | PASS | FAIL | Durasi | Bukti |
|----|-------|-------|-------|------|------|--------|-------|
| 1 | Portal Beranda (`/`) | `test_fitur_portal.py` | 9 | 9 | 0 | 21,4 s | `bukti_fitur_portal.png` |
| 2 | Login Pegawai SSO (`/sso/login.php`) | `test_fitur_login.py` | 10 | 10 | 0 | 40,7 s | `bukti_fitur_login.png` |
| 3 | Penilaian Pelayanan (`/yanlik/`) | `test_fitur_yanlik.py` | 10 | 8 | 2 | 66,4 s | `bukti_fitur_yanlik.png` |
| 4 | Navigasi Survey Kepuasan Masyarakat | `test_fitur_survei.py` | 8 | 8 | 0 | 7,6 s | `bukti_fitur_survei.png` |
| **Total** | **4 fitur** | **4 skrip** | **37** | **35** | **2** | **136,1 s** | **4 berkas PNG** |

**Tingkat keberhasilan:** 35/37 kasus = **94,6 %**.
**Kasus gagal:** Y-08 (validasi NIP menerima huruf) dan Y-10 (waktu muat `/yanlik/` melewati ambang 6.000 ms).

Seluruh skrip dieksekusi dengan `python -B` sehingga tidak ada folder `__pycache__` yang terbentuk; isi folder hanya berkas datar (tidak ada subfolder).

---

## 2. Lingkup dan Batasan

**Lingkup yang diuji (black-box, hanya dari luar):**

1. **Portal Beranda** — judul halaman, identitas portal, dua kartu layanan publik, tombol SSO, navigasi ke SSO, waktu muat, perilaku URL lama, tata letak ponsel.
2. **Login Pegawai SSO** — struktur field, validasi klien, penolakan kredensial salah, ketiadaan sesi setelah gagal login, penanganan muatan SQL injection dan XSS, perlindungan halaman portal, perilaku logout, waktu muat.
3. **Penilaian Pelayanan** — elemen form, kelengkapan kartu petugas, opsi kepuasan, validasi klien, perilaku pencarian petugas (termasuk kata kunci pendek dan tanpa hasil), validasi NIP, tata letak ponsel, waktu muat.
4. **Navigasi Survey Kepuasan Masyarakat** — keberadaan kartu, tujuan tautan, pembukaan tab baru, penanganan tujuan yang tidak terjangkau, rute alternatif, konsistensi tautan antar kartu, kelengkapan elemen kartu.

**Batasan yang disengaja:**

- Tidak ada pengiriman data yang mengubah produksi: form penilaian **tidak pernah** dikirim, dan tidak ada akun asli yang dipakai.
- Login hanya diuji dengan **skenario negatif** memakai identitas sintetis `qa_dummy_user_2026`.
- Pengujian dilakukan dari satu mesin dan satu jaringan (bukan uji beban), sehingga angka waktu respons bersifat indikatif dan dipengaruhi kondisi host.
- Validasi yang hanya berjalan di server (misalnya aturan bisnis penyimpanan penilaian) tidak dapat diverifikasi tanpa mengirim data, sehingga tidak diuji.

---

## 3. Alasan Memilih Automated Black-Box Testing dengan Selenium

1. **Objek uji adalah sistem yang sudah berjalan dan tidak dapat diubah.** Portal adalah aplikasi PHP pihak ketiga yang sudah terpasang; pengujian harus dilakukan dari luar tanpa akses kode sumber atau basis data. Black-box testing adalah satu-satunya pendekatan yang sesuai.
2. **Perilaku yang dinilai adalah perilaku antarmuka nyata.** Banyak temuan hanya muncul saat halaman dirender browser: validasi HTML5 menahan submit, dropdown saran yang muncul/hilang, tab baru saat kartu layanan diklik, dan lebar dokumen pada viewport ponsel. Alat uji API atau HTTP client tidak dapat mengamati hal-hal ini.
3. **Mengikuti ISO/IEC 25002:2024 klausul 8.2.4** yang menyatakan bahwa evaluator "can design test cases and conduct a suite of quality assurance procedures", dan bahwa tiap quality model "can guide the assembly of test suites that fully exercise and evaluate the quality attributes of an information system". Selenium memungkinkan rangkaian kasus disusun per fitur dan dieksekusi berulang.
4. **Reproducible dan dapat diaudit.** Setiap kasus punya kode (P/L/Y/S), harapan, hasil aktual, durasi, status PASS/FAIL, dan berkas bukti. Eksekusi ulang menghasilkan angka yang dapat dibandingkan.
5. **Efisien untuk regresi.** 37 kasus selesai dalam ±2,3 menit tanpa interaksi manual, sehingga dapat dijalankan setiap kali ada perubahan.
6. **Bukti objektif untuk verification dan validation.** Sesuai ISO/IEC 25002:2024 klausul 3.33 dan 3.32, keduanya menuntut "objective evidence"; screenshot dan log eksekusi berfungsi sebagai bukti tersebut.

---

## 4. Landasan Teori dan Kutipan Resmi ISO/IEC 25002:2024

### 4.1 Quality model sebagai kerangka acuan

ISO/IEC 25002:2024 klausul 1 (Scope):

> "This document establishes a framework for defining quality models which are composed of quality characteristics and sub-characteristics."

Klausul 3.21 mendefinisikan quality model:

> "defined set of characteristics and of relationships between them, which provides a framework for specifying quality requirements and evaluating the quality"

Klausul 6 (Quality model overview) menegaskan fungsi praktisnya:

> "Quality models are used for specifying quality requirements (quality requirements division), establishing quality measures (quality measurement division), and performing quality evaluations (quality evaluation division)."

**Penerapan:** quality model dipakai sebagai kerangka untuk menurunkan kebutuhan kualitas portal menjadi karakteristik (fungsionalitas, kinerja, keamanan, kemudahan interaksi), lalu menjadi kasus uji yang konkret. Model tidak berhenti sebagai konsep, tetapi dipakai untuk menyusun test suite.

### 4.2 Quality characteristic, sub-characteristic, dan quality property

- Klausul 3.17 — quality characteristic: *"category of quality attributes that bears on the quality of the ICT product or information system"*.
- Klausul 3.24 — quality sub-characteristic: *"set of one or more quality properties that represent a unique aspect of a quality characteristic"*.
- Klausul 3.22 — quality property: *"property of a target entity that is related to a quality measure element and which can be quantified by a measurement method"*.

**Penerapan:** empat fitur diperlakukan sebagai sub-characteristic turunan dari karakteristik yang disebut ISO/IEC 25002:2024 sendiri pada klausul 7.4 dan 8.1, yaitu **functional suitability, performance efficiency, security, dan interaction capability**. Setiap properti yang diamati (judul halaman, jumlah kartu, atribut `required`, `href`, status navigasi, waktu respons) adalah quality property yang dapat diukur dengan metode pengukuran yang eksplisit (Selenium + Performance API).

Catatan kejujuran akademik: ISO/IEC 25002:2024 adalah standar **kerangka** quality model, bukan standar teknik pengujian. Definisi rinci karakteristik tersebut berada pada ISO/IEC 25010 yang dirujuk standar ini (Bibliography [10]); 25002 sendiri yang menyediakan struktur, tata kelola, dan keterkaitan model–measure–evaluation yang dipakai di laporan ini.

### 4.3 Quality measure dan quality measure element (QME)

- Klausul 3.20 — QME: *"measure defined in terms of a property and the measurement method for quantifying it, including optionally the transformation by a mathematical function"*.
- Klausul 3.19 — quality measure: *"derived measure that is defined as a measurement function of two or more values of quality measure elements"*.
- Klausul 7.1: *"Each quality characteristic or sub-characteristic is related to one or more quality measures whose definition and calculation are described in the quality measurement division."*

**Penerapan — pemetaan properti → QME → measure:**

| Quality property | QME (metode) | Quality measure |
|---|---|---|
| Judul & elemen wajib halaman | `driver.title`, pencarian selector CSS | Rasio halaman dengan judul/elemen sesuai (1/0 per kasus) |
| Atribut validasi form | `get_attribute("required")`, `checkValidity()` | Jumlah field wajib yang benar |
| Tujuan tautan | `get_attribute("href")`, `target` | Kesesuaian URL (cocok/tidak) |
| Waktu respons | `PerformanceNavigationTiming.responseEnd` | Waktu respons halaman (ms) |
| Tata letak ponsel | `scrollWidth` vs `innerWidth` via CDP emulation 390×844 | Selisih lebar (px) |
| Status keseluruhan | Agregasi status kasus | Persentase kasus lulus (%) |

Contoh perhitungan quality measure: **tingkat keberhasilan = 35 PASS / 37 kasus × 100 % = 94,6 %**.

### 4.4 Quality evaluation

Klausul 8.2.4 (Quality evaluation):

> "Quality assurance professionals, acceptance testers, independent evaluators, acquisition managers, and other stakeholders can design test cases and conduct a suite of quality assurance procedures."

> "Each of the quality models can guide the assembly of test suites that fully exercise and evaluate the quality attributes of an information system."

**Penerapan:** 37 kasus disusun sebagai satu suite yang dibagi empat (satu per fitur), masing-masing mengevaluasi atribut kualitas yang berbeda: struktur dan navigasi (portal), kontrol akses (login), validasi masukan (penilaian), dan integritas tautan layanan (survei).

### 4.5 Quality measurement

Klausul 8.2.5 (Quality measurement):

> "Measurement and quality assurance staff can use quality measurement division quality measurement standards based on quality model division quality models for selecting quality measures to evaluate whether quality requirements and criteria have been satisfied."

**Penerapan:** setiap kasus punya kriteria lulus yang eksplisit dan terukur, bukan penilaian subjektif:

- Judul harus memuat frasa tertentu (bukan "terlihat benar").
- Jumlah kartu harus tepat 2; kartu petugas harus 6; opsi kepuasan harus 4 dan berurutan.
- Waktu respons harus ≤ 6.000 ms.
- Setelah login gagal, URL harus tetap di `/sso/login.php` dan field `identitas` masih ada.
- Pada viewport 390 px, `scrollWidth` tidak boleh melebihi `innerWidth` lebih dari 2 px.

Ambang waktu 6.000 ms diperlakukan sebagai **kondisi** persyaratan kualitas, sejalan dengan klausul 7.4:

> "Quality requirements can become conditional under different contexts of use. For example, response time can include conditional criteria to specify needs for different types of consumers with varying internet connection bandwidths..."

### 4.6 Verification dan validation

Klausul 3.33 — verification:

> "confirmation, through the provision of objective evidence, that specified requirements have been fulfilled"

Klausul 3.32 — validation:

> "confirmation, through the provision of objective evidence, that the requirements for a specific intended use or application have been fulfilled"

Introduction (hal. v) menempatkan keduanya dalam satu kerangka:

> "A quality model can be used as an objective reference supporting requirements definition, evaluation, and validation/verification."

**Penerapan pada suite ini:**

| Aspek | Pertanyaan | Kasus |
|---|---|---|
| **Verification** (memenuhi spesifikasi yang ditetapkan) | Apakah UI memenuhi kontrak yang dinyatakan: judul, jumlah elemen, atribut `required`, `href`, `target`? | P-01…P-05, L-01, L-02, Y-01…Y-04, S-01, S-02, S-06, S-07 |
| **Validation** (memenuhi penggunaan yang dimaksud) | Apakah alur nyata berjalan sesuai tujuan: navigasi SSO, login ditolak, sesi tidak terbentuk, portal terlindungi, tautan layanan dapat dipakai, form tetap terpakai di ponsel? | P-06, P-09, L-03…L-09, Y-05…Y-09, S-03…S-05 |
| **Measurement** (dasar angka) | Berapa waktu respons, berapa persen kasus lulus? | P-07, L-10, Y-10, S-08 |

---

## 5. Lingkungan dan Cara Menjalankan

**Lingkungan eksekusi**

| Komponen | Nilai |
|---|---|
| Sistem operasi | Windows (host pengujian) |
| Python | 3.13.7 |
| Selenium | 4.54.0 |
| Browser | Microsoft Edge 158.0.4370.61, mode `--headless=new` |
| WebDriver | msedgedriver 158.0.4370.61 (`.qa_tools/driver/msedgedriver.exe`) |
| Viewport desktop | 1280×900 |
| Viewport ponsel | 390×844 (CDP `Emulation.setDeviceMetricsOverride`, mobile) |
| Strategi page load | `eager` (DOM siap lebih dulu; aset statis situs lambat) |
| Ambang waktu respons | 6.000 ms |

**Perintah eksekusi** (dari dalam folder `testing otomatis`):

```bash
python -B test_fitur_portal.py
python -B test_fitur_login.py
python -B test_fitur_yanlik.py
python -B test_fitur_survei.py
```

Setiap skrip keluar dengan kode `0` bila semua kasusnya PASS dan `1` bila ada FAIL. Log lengkap keempat eksekusi tersimpan di `log_eksekusi_testing.txt`.

---

## 6. Detail Test Case per Fitur

### 6.1 Fitur Portal Beranda (`test_fitur_portal.py`) — 9 kasus, 9 PASS

| ID | Test case | Jenis | Hasil aktual | Status | Durasi | Bukti |
|---|---|---|---|---|---|---|
| P-01 | Judul halaman beranda sesuai | Positif | `title='Portal Layanan Terpadu - Balai Penilaian Kompetensi'` | PASS | 17 ms | bukti_fitur_portal.png |
| P-02 | Identitas portal tampil (merek + heading) | Positif | Navbar "PORTAL LAYANAN TERPADU…", `h1='Layanan Balai Penilaian Kompetensi'` | PASS | 138 ms | bukti_fitur_portal.png |
| P-03 | Dua kartu layanan publik tampil | Positif | 2 kartu: "Penilaian Pelayanan" / "Survey Kepuasan Masyarakat" | PASS | 62 ms | bukti_fitur_portal.png |
| P-04 | Kelengkapan elemen tiap kartu layanan | Positif | Keduanya: lencana AKSES PUBLIK, teks "Buka Layanan", 1 panah | PASS | 148 ms | bukti_fitur_portal.png |
| P-05 | Tombol Login Pegawai (SSO) tersedia | Positif | `href='https://www.balaipensi.my.id/sso/login.php'` | PASS | 38 ms | bukti_fitur_portal.png |
| P-06 | Navigasi tombol SSO menuju halaman login | Positif | Berpindah ke `/sso/login.php`, judul "Portal Single Sign-On" | PASS | 5.222 ms | bukti_fitur_portal.png |
| P-07 | Waktu muat beranda masih wajar | Positif | `responseEnd=5244 ms` (ambang 6.000 ms) | PASS | 5.314 ms | bukti_fitur_portal.png |
| P-08 | URL lama `/login.php` tidak menyajikan form login | Negatif | `form login=0`; halaman hanya pesan server generik | PASS | 2.134 ms | bukti_fitur_portal.png |
| P-09 | Tata letak beranda tidak melebar di layar ponsel | Positif | `scrollWidth=390 px` vs `viewport=390 px` | PASS | 1.858 ms | bukti_fitur_portal.png |

Bukti: `bukti_fitur_portal.png`.

### 6.2 Fitur Login Pegawai SSO (`test_fitur_login.py`) — 10 kasus, 10 PASS

Seluruh kasus memakai data sintetis; tidak ada akun asli dan tidak ada kredensial tersimpan.

| ID | Test case | Jenis | Hasil aktual | Status | Durasi | Bukti |
|---|---|---|---|---|---|---|
| L-01 | Halaman login SSO tampil | Positif | Judul "Portal Single Sign-On", heading "PORTAL SINGLE SIGN-ON" | PASS | 69 ms | bukti_fitur_login.png |
| L-02 | Struktur field login sesuai kontrak | Positif | `identitas` text + required, `password` password + required, action `login.php` | PASS | 120 ms | bukti_fitur_login.png |
| L-03 | Submit kosong ditahan validasi klien | Negatif | URL tetap, `form.checkValidity()=false` | PASS | 1.634 ms | bukti_fitur_login.png |
| L-04 | Kredensial dummy ditolak dengan pesan galat | Negatif | Pesan "Username/NIP atau kata sandi tidak sesuai."; tetap di `/sso/login.php` | PASS | 1.898 ms | bukti_fitur_login.png |
| L-05 | Percobaan login gagal tidak membentuk sesi | Negatif | `/sso/portal.php` tetap menampilkan form login | PASS | 6.778 ms | bukti_fitur_login.png |
| L-06 | Muatan SQL injection tidak meloloskan autentikasi | Negatif | `' OR '1'='1` → tetap di halaman login | PASS | 3.936 ms | bukti_fitur_login.png |
| L-07 | Muatan XSS tidak dieksekusi/tercermin mentah | Negatif | Payload tidak tercermin sebagai tag; tidak ada alert | PASS | 4.202 ms | bukti_fitur_login.png |
| L-08 | Halaman portal tidak dapat diakses tanpa sesi | Negatif | Tanpa sesi → diarahkan ke `/sso/login.php` | PASS | 3.566 ms | bukti_fitur_login.png |
| L-09 | Logout tanpa sesi tidak membuka akses | Negatif | `/sso/logout.php` berakhir di form login | PASS | 3.927 ms | bukti_fitur_login.png |
| L-10 | Waktu muat halaman login masih wajar | Positif | `responseEnd=1931 ms` (ambang 6.000 ms) | PASS | 2.002 ms | bukti_fitur_login.png |

Bukti: `bukti_fitur_login.png` (menampilkan pesan penolakan kredensial dummy).

### 6.3 Fitur Penilaian Pelayanan (`test_fitur_yanlik.py`) — 10 kasus, 8 PASS, 2 FAIL

Tidak ada penilaian yang dikirim ke server. Nama dan foto petugas tidak disalin ke skrip, log, maupun laporan; pada berkas bukti, area kartu petugas sengaja diblur.

| ID | Test case | Jenis | Hasil aktual | Status | Durasi | Bukti |
|---|---|---|---|---|---|---|
| Y-01 | Halaman penilaian pelayanan tampil | Positif | Judul "Penilaian Pelanggan", instansi & layanan sesuai | PASS | 74 ms | bukti_fitur_yanlik.png |
| Y-02 | Form penilaian dan tombol simpan tersedia | Positif | `method=POST`, tombol "SIMPAN PENILAIAN" | PASS | 64 ms | bukti_fitur_yanlik.png |
| Y-03 | Kartu petugas lengkap dan dapat dipilih | Positif | 6 kartu; radio wajib=6; gambar+alt valid=6; label nama=6 | PASS | 573 ms | bukti_fitur_yanlik.png |
| Y-04 | Empat opsi tingkat kepuasan tersedia | Positif | Puas / Cukup Puas / Kurang Puas / Tidak Puas, berurutan | PASS | 57 ms | bukti_fitur_yanlik.png |
| Y-05 | Submit tanpa isian ditahan validasi klien | Negatif | URL tetap, `form.checkValidity()=false`, tidak ada data terkirim | PASS | 1.659 ms | bukti_fitur_yanlik.png |
| Y-06 | Kata kunci < 3 karakter tidak memicu saran | Negatif | Dropdown `display='none'` | PASS | 1.797 ms | bukti_fitur_yanlik.png |
| Y-07 | Kata kunci tanpa hasil ditangani tanpa galat | Negatif | Dropdown tertutup; label berubah menjadi "NIP Anda (Ketik Manual)" | PASS | 23.061 ms | bukti_fitur_yanlik.png |
| Y-08 | NIP menolak karakter non-numerik | Negatif | `nilai='abcdef'` diterima; `checkValidity()=true` | **FAIL** | 140 ms | bukti_fitur_yanlik.png |
| Y-09 | Form tetap rapi di layar ponsel | Positif | `scrollWidth=390 px` vs `viewport=390 px` | PASS | 14.506 ms | bukti_fitur_yanlik.png |
| Y-10 | Waktu muat halaman penilaian masih wajar | Positif | `responseEnd=6353 ms` (ambang 6.000 ms) | **FAIL** | 6.421 ms | bukti_fitur_yanlik.png |

Bukti: `bukti_fitur_yanlik.png` (daftar petugas diblur, fokus pada opsi penilaian dan tombol simpan).

### 6.4 Fitur Navigasi Survey Kepuasan Masyarakat (`test_fitur_survei.py`) — 8 kasus, 8 PASS

| ID | Test case | Jenis | Hasil aktual | Status | Durasi | Bukti |
|---|---|---|---|---|---|---|
| S-01 | Kartu Survey Kepuasan Masyarakat tersedia | Positif | Kartu ditemukan dengan deskripsi layanan | PASS | 248 ms | bukti_fitur_survei.png |
| S-02 | Tautan survei mengarah ke layanan yang benar | Positif | `href='https://link-survey-skm.com'`, `target='_blank'` | PASS | 89 ms | bukti_fitur_survei.png |
| S-03 | Klik kartu membuka layanan pada tab terpisah | Positif | Tab baru terbuka pada URL tujuan | PASS | 437 ms | bukti_fitur_survei.png |
| S-04 | Tujuan survei yang tidak terjangkau ditangani browser | Negatif | Halaman error: "server IP address could not be found" | PASS | 46 ms | bukti_fitur_survei.png |
| S-05 | Rute alternatif `/survei.php` tidak menyediakan form | Negatif | `field kepuasan=0`, `tombol simpan=0` | PASS | 203 ms | bukti_fitur_survei.png |
| S-06 | Tautan antar kartu layanan tidak tertukar | Positif | Penilaian → `link-penilaian-pelayanan.com`; Survei → `link-survey-skm.com` | PASS | 275 ms | bukti_fitur_survei.png |
| S-07 | Setiap kartu punya deskripsi dan penanda tautan | Positif | Deskripsi > 20 karakter, 1 panah per kartu | PASS | 64 ms | bukti_fitur_survei.png |
| S-08 | Waktu muat beranda sebelum navigasi masih wajar | Positif | `responseEnd=79 ms` (ambang 6.000 ms) | PASS | 138 ms | bukti_fitur_survei.png |

Bukti: `bukti_fitur_survei.png`.

---

## 7. Temuan

### T-01 — Field NIP menerima karakter non-numerik (FAIL, Y-08)

Field `nip_penilai` menerima nilai `abcdef` dan tetap dianggap valid (`checkValidity()=true`). Tidak ada atribut `pattern`, `maxlength`, maupun `inputmode` numerik. Dampak: identitas penilai dapat tersimpan tidak valid, sehingga rekapitulasi penilaian berisiko tidak akurat. Saran: tambahkan `pattern="[0-9]{8,18}"` atau validasi server-side disertai pesan galat.

### T-02 — Waktu muat `/yanlik/` tidak konsisten dan melewati ambang (FAIL, Y-10)

Pada eksekusi terakhir `responseEnd=6353 ms` (melewati ambang 6.000 ms). Pada eksekusi-eksekusi sebelumnya halaman yang sama tercatat 2.960 ms dan 3.327 ms, dan pernah melewati 30 detik saat pengembangan. Variasi ini menunjukkan masalah kinerja sisi server/aset, bukan sekadar noise pengukuran; halaman memuat 6 foto petugas berukuran penuh tanpa lazy-loading. Saran: kompresi/`loading="lazy"` pada gambar, dan pengecekan cache aset.

### T-03 — Tautan layanan publik tidak dapat dijangkau (temuan dari S-04)

Kedua kartu layanan mengarah ke domain yang tidak dapat di-resolve (`link-penilaian-pelayanan.com`, `link-survey-skm.com`): browser menampilkan "server IP address could not be found". Konsekuensinya, tombol "Buka Layanan" belum berfungsi bagi masyarakat meskipun elemen dan tautannya benar. Saran: perbaiki DNS/domain tujuan atau arahkan ke rute internal.

### T-04 — Halaman error generik untuk rute yang tidak ada (minor, dari P-08 dan S-05)

`/login.php` dan `/survei.php` mengembalikan pesan server `[an error occurred while processing this directive]`, bukan halaman 404 yang informatif. Tidak membocorkan data, tetapi menurunkan kualitas interaksi.

### T-05 — Daftar direktori `/sso/` terbuka (temuan inspeksi manual, di luar 37 kasus otomatis)

Permintaan `GET https://www.balaipensi.my.id/sso/` menampilkan halaman "Index of /sso" yang memaparkan nama berkas internal (`config.php`, `super_admin.php`, `kelola_aplikasi.php`, dan lain-lain). Ini adalah information disclosure yang memudahkan pemetaan serangan. Saran: matikan directory listing. Temuan ini berasal dari inspeksi HTTP manual saat menyusun skenario, bukan dari skrip Selenium, dan dicatat terpisah agar tidak dihitung sebagai hasil otomatis.

**Hal positif yang terverifikasi otomatis:** struktur portal konsisten; kontrol akses login berjalan benar (kredensial salah ditolak dengan pesan jelas, tidak membentuk sesi, halaman portal terlindungi, logout aman); muatan SQL injection dan XSS tidak tembus; validasi klien menahan submit kosong pada form penilaian; tata letak tidak melebar pada viewport 390 px; tautan antar kartu layanan tidak tertukar.

---

## 8. Kesimpulan

1. **Hasil kuantitatif.** 37 kasus uji otomatis dieksekusi pada 4 fitur; **35 PASS (94,6 %) dan 2 FAIL**, total waktu eksekusi 136,1 s. Kegagalan terpusat pada satu fitur (Penilaian Pelayanan), yaitu validasi NIP dan kinerja pemuatan halaman.
2. **Kualitas fungsional.** Alur utama portal berjalan sesuai harapan: navigasi ke SSO, penolakan kredensial tidak sah, perlindungan halaman portal, penanganan input berbahaya, serta konsistensi tautan layanan. Ini adalah **verification** terhadap kontrak antarmuka yang ditetapkan (klausul 3.33) sekaligus **validation** bahwa alur digunakan sebagaimana dimaksud (klausul 3.32).
3. **Kualitas non-fungsional.** Tata letak responsif terbukti tidak melebar pada 390 px; waktu respons bervariasi 79–6.353 ms, dengan satu halaman melewati ambang 6.000 ms. Kinerja adalah area yang paling perlu diperbaiki.
4. **Peran ISO/IEC 25002:2024.** Standar ini menyediakan kerangka yang membuat pengujian dapat dipertanggungjawabkan: quality model menuntun pemilihan karakteristik, quality property/QME menuntun pemilihan metode ukur, dan quality measure memberi angka yang dapat dibandingkan (94,6 %; waktu respons ms; jumlah elemen). Tanpa kerangka ini, "lulus/gagal" akan menjadi penilaian subjektif.
5. **Keterbatasan.** Pengujian dilakukan dari satu host dan satu jaringan, tanpa uji beban, tanpa akun asli, dan tanpa pengiriman data yang mengubah produksi. Temuan server-side di luar jangkauan black-box (misalnya aturan penyimpanan penilaian) tidak diverifikasi dan tidak diklaim.

---

## 9. Pernyataan Integritas Data dan Kredensial

- Tidak ada kredensial asli, token, API key, atau kata sandi nyata di dalam skrip, log, maupun laporan ini. Login hanya memakai identitas sintetis `qa_dummy_user_2026` dengan kata sandi dummy.
- Tidak ada penilaian yang dikirim ke server; form penilaian hanya diperiksa validasinya di sisi klien.
- Nama, NIP, dan foto petugas tidak disalin ke skrip, log, atau laporan. Bukti `bukti_fitur_yanlik.png` dibuat dengan memblur area kartu petugas agar data pribadi tidak dapat dibaca.
- Berkas di folder ini hanya berupa berkas datar: 4 skrip Python, 4 screenshot PNG, 1 log eksekusi, dan laporan ini. Tidak ada subfolder dan tidak ada `__pycache__`.

---

## Lampiran — Daftar Berkas

| Berkas | Keterangan |
|---|---|
| `test_fitur_portal.py` | 9 kasus pengujian Portal Beranda |
| `test_fitur_login.py` | 10 kasus pengujian negatif Login SSO |
| `test_fitur_yanlik.py` | 10 kasus pengujian Penilaian Pelayanan |
| `test_fitur_survei.py` | 8 kasus pengujian navigasi Survey Kepuasan Masyarakat |
| `bukti_fitur_portal.png` | Bukti visual beranda (desktop 1280×900) |
| `bukti_fitur_login.png` | Bukti pesan penolakan kredensial dummy |
| `bukti_fitur_yanlik.png` | Bukti bagian penilaian; kartu petugas diblur |
| `bukti_fitur_survei.png` | Bukti kartu Survey Kepuasan Masyarakat |
| `log_eksekusi_testing.txt` | Log lengkap 4 eksekusi (perintah, waktu, hasil per kasus, exit code) |
| `HASIL_TESTING_OTOMATIS.md` | Laporan ini |
