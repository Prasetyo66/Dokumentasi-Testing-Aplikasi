#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pengujian otomatis black-box (Selenium) - Fitur e-Surat / SPA (READ-ONLY).

Objek uji : https://www.balaipensi.my.id/esurat/dashboard.php
            (login melalui SSO: /sso/login.php?redirect=esurat)
Acuan     : ISO/IEC 25002:2024 - SQuaRE, Quality model overview and usage
            (quality model, quality property/QME, quality measurement,
             quality evaluation, verification dan validation).

ATURAN KETAT - TIDAK MENGUBAH DATA PRODUKSI:
  * Tidak ada aksi CREATE / UPDATE / DELETE dan tidak ada perubahan status
    maupun nomor surat.
  * Hanya observasi: autentikasi, menu, tabel, filter status, pencarian,
    pratinjau detail (read-only), dan navigasi. Semua form modal hanya
    dibuka lalu ditutup dengan tombol BATAL; tidak pernah disubmit.
  * Kredensial diambil dari variabel lingkungan ESURAT_USER / ESURAT_PASS,
    tidak ditulis di dalam berkas ini.

Jalankan: ESURAT_USER=... ESURAT_PASS=... python -B test_fitur_esurat.py
Bukti    : bukti_fitur_esurat.png (satu folder dengan skrip ini)
"""

import json
import os
import sys
import time
from urllib.parse import quote

from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from selenium.webdriver.support.ui import WebDriverWait

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

BASE = "https://www.balaipensi.my.id"
JALUR_LOGIN = "sso/login.php?redirect=esurat"
JALUR_DASHBOARD = "esurat/dashboard.php"
FITUR = "e-Surat / SPA (read-only)"
BERKAS_BUKTI = "bukti_fitur_esurat.png"
AMBANG_MUAT_MS = 6000
TIMEOUT = 40

# Kredensial sementara: dibaca dari lingkungan, bukan ditulis di berkas ini.
USER = os.getenv("ESURAT_USER", "MASUKKAN_USER")
PASS = os.getenv("ESURAT_PASS", "MASUKKAN_PASS")

DUMMY_IDENTITAS = "qa_dummy_user_2026"
DUMMY_SANDI = "Salah#2026"

DIREKTORI = os.path.dirname(os.path.abspath(__file__))
AKAR = os.path.dirname(DIREKTORI)

KANDIDAT_EDGE = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/microsoft-edge",
]
KANDIDAT_DRIVER = [
    os.path.join(AKAR, ".qa_tools", "driver", "msedgedriver.exe"),
    os.environ.get("MSEDGEDRIVER", ""),
]


def buat_driver():
    opsi = Options()
    opsi.page_load_strategy = "eager"
    for argumen in (
        "--headless=new",
        "--window-size=1366,768",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--disable-extensions",
        "--log-level=3",
    ):
        opsi.add_argument(argumen)

    edge = next((p for p in KANDIDAT_EDGE if os.path.exists(p)), None)
    if edge:
        opsi.binary_location = edge
    driver = next((p for p in KANDIDAT_DRIVER if p and os.path.exists(p)), None)
    if driver:
        return webdriver.Edge(options=opsi, service=Service(executable_path=driver))
    return webdriver.Edge(options=opsi)


def tunggu_siap(driver):
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: d.execute_script("return document.readyState") in ("interactive", "complete"))


def waktu_respons(driver):
    try:
        return int(driver.execute_script(
            "const n = performance.getEntriesByType('navigation')[0];"
            "return n ? Math.round(n.responseEnd) : 0;"))
    except WebDriverException:
        return 0


def buka_login(driver):
    mulai = time.time()
    driver.get(BASE + "/" + JALUR_LOGIN)
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: len(d.find_elements(By.NAME, "identitas")) > 0)
    return round((time.time() - mulai) * 1000)


def isi_login(driver, identitas, sandi):
    bidang = driver.find_element(By.NAME, "identitas")
    bidang.clear()
    bidang.send_keys(identitas)
    pw = driver.find_element(By.NAME, "password")
    pw.clear()
    pw.send_keys(sandi)


def klik_masuk(driver):
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()


def login_sah(driver):
    """Login dengan akun sementara; mengembalikan lama (ms) sampai dashboard siap."""
    buka_login(driver)
    isi_login(driver, USER, PASS)
    klik_masuk(driver)
    mulai = time.time()
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: "dashboard.php" in d.current_url and len(d.find_elements(By.CSS_SELECTOR, "table.table-modern")) > 0)
    return round((time.time() - mulai) * 1000)


def baris_surat(driver):
    return driver.find_elements(By.CSS_SELECTOR, "table.table-modern tbody tr")


def badge_status(driver):
    return [" ".join(e.text.split()) for e in
            driver.find_elements(By.CSS_SELECTOR, "table.table-modern tbody .badge-status")]


PEMANTAU_JS = """
window.__qalog = [];
const asli = window.fetch;
window.fetch = function () {
    const arg = arguments[0];
    const url = (arg && arg.url) ? arg.url : String(arg);
    const metode = (arguments[1] && arguments[1].method) ? arguments[1].method : 'GET';
    window.__qalog.push(metode + ' ' + url);
    return asli.apply(this, arguments);
};
const buka = XMLHttpRequest.prototype.open;
XMLHttpRequest.prototype.open = function (m, u) {
    window.__qalog.push(m + ' ' + u);
    return buka.apply(this, arguments);
};
"""


HASIL = []


def uji(kode, nama, jenis, harapan, fungsi):
    mulai = time.time()
    try:
        lulus, aktual = fungsi()
    except Exception as galat:
        lulus = False
        aktual = "EXCEPTION %s: %s" % (type(galat).__name__, str(galat).splitlines()[0][:180])
    durasi = round((time.time() - mulai) * 1000)
    status = "PASS" if lulus else "FAIL"
    HASIL.append({
        "kode": kode, "nama": nama, "jenis": jenis, "harapan": harapan,
        "aktual": aktual, "status": status, "durasi_ms": durasi,
    })
    print("[%s] %s | %s | %s | %d ms" % (status, kode, nama, jenis, durasi))
    print("        harapan : %s" % harapan)
    print("        aktual  : %s" % aktual)


def main():
    if not USER or USER.startswith("MASUKKAN") or not PASS or PASS.startswith("MASUKKAN"):
        print("KREDENSIAL BELUM DIISI: set variabel lingkungan ESURAT_USER dan ESURAT_PASS.")
        return 2

    mulai_total = time.time()
    driver = buat_driver()
    driver.set_page_load_timeout(60)
    print("Browser  : Edge %s (headless)" % driver.capabilities.get("browserVersion"))
    print("Viewport : 1366x768 | mode uji: READ-ONLY (tanpa simpan/ubah/hapus)")
    print("-" * 78)

    # ---------- Skenario negatif: belum login ----------
    def e01():
        diarahkan = buka_login_saja(driver)
        ada_form = len(driver.find_elements(By.NAME, "identitas")) > 0
        return diarahkan and ada_form, "url='%s' | form login tampil=%s" % (
            driver.current_url, ada_form)

    uji("E-01", "Dashboard e-Surat tidak dapat dibuka tanpa sesi", "Negatif",
        "Akses langsung /esurat/dashboard.php diarahkan ke form login SSO", e01)

    def e02():
        buka_login(driver)
        isi_login(driver, DUMMY_IDENTITAS, DUMMY_SANDI)
        klik_masuk(driver)
        tunggu_siap(driver)
        pesan = [e.text.strip() for e in driver.find_elements(By.CSS_SELECTOR, ".alert-err")]
        lulus = ("sso/login.php" in driver.current_url
                 and len(driver.find_elements(By.NAME, "identitas")) > 0
                 and len(pesan) > 0)
        return lulus, "pesan='%s' | url tetap di form login=%s" % (
            pesan[0][:80] if pesan else "(tidak ada)", "sso/login.php" in driver.current_url)

    uji("E-02", "Kredensial dummy ditolak pada login e-Surat", "Negatif",
        "Tetap di form login SSO dan muncul pesan kredensial tidak sesuai", e02)

    # ---------- Skenario positif: masuk dashboard ----------
    ms_masuk = login_sah(driver)
    ms_respons = waktu_respons(driver)
    print("Login    : %d ms | responseEnd dashboard: %d ms" % (ms_masuk, ms_respons))
    print("-" * 78)

    uji("E-03", "Akun sementara berhasil masuk ke dashboard e-Surat", "Positif",
        "URL berakhir di /esurat/dashboard.php dan judul memuat 'E-Surat'",
        lambda: (
            driver.current_url.endswith("/esurat/dashboard.php") and "E-Surat" in driver.title,
            "url='%s' | title='%s'" % (driver.current_url, driver.title)))

    def e04():
        merek = driver.find_element(By.CSS_SELECTOR, ".nav-brand .title").text.strip()
        aktif = driver.find_element(By.CSS_SELECTOR, ".nav-link.active").text.strip()
        keluar = driver.find_element(By.CSS_SELECTOR, "a.btn-logout").text.strip()
        tautan_logout = driver.find_element(By.CSS_SELECTOR, "a.btn-logout").get_attribute("href") or ""
        lulus = ("E-SURAT" in merek.upper() and "DASHBOARD" in aktif.upper()
                 and "KELUAR" in keluar.upper() and tautan_logout.endswith("logout.php"))
        return lulus, "merek='%s' | menu aktif='%s' | tombol='%s'" % (merek, aktif, keluar)

    uji("E-04", "Header dan menu utama e-Surat tampil", "Positif",
        "Merek 'E-SURAT / SPA', menu aktif DASHBOARD SURAT, dan tombol KELUAR ada", e04)

    def e05():
        kolom = [" ".join(e.text.split()) for e in
                 driver.find_elements(By.CSS_SELECTOR, "table.table-modern thead th")]
        diharapkan = ["TANGGAL", "PEMOHON & PERIHAL SURAT", "TUJUAN & JENIS",
                      "UNDUH BERKAS", "STATUS ALUR", "AKSI"]
        lulus = kolom == diharapkan
        return lulus, "%d kolom: %s" % (len(kolom), " | ".join(kolom))

    uji("E-05", "Struktur tabel daftar surat sesuai kontrak", "Positif",
        "Enam kolom berurutan: Tanggal, Pemohon & Perihal, Tujuan & Jenis, Unduh Berkas, Status Alur, Aksi", e05)

    def e06():
        baris = baris_surat(driver)
        lengkap = 0
        for b in baris:
            sel = b.find_elements(By.TAG_NAME, "td")
            if (len(sel) == 6 and sel[0].text.strip() and sel[1].text.strip()
                    and sel[2].text.strip() and b.find_elements(By.CSS_SELECTOR, ".badge-status")
                    and b.find_elements(By.CSS_SELECTOR, "button.btn-action-view")):
                lengkap += 1
        lulus = len(baris) > 0 and lengkap == len(baris)
        return lulus, "%d baris, %d lengkap (tanggal+perihal+tujuan+status+tombol aksi)" % (
            len(baris), lengkap)

    uji("E-06", "Setiap baris daftar surat berisi data lengkap", "Positif",
        "Semua baris punya tanggal, pemohon/perihal, tujuan/jenis, lencana status, dan tombol aksi", e06)

    def e07():
        tab = driver.find_elements(By.CSS_SELECTOR, ".status-tab-item")
        angka = [e.text.strip() for e in driver.find_elements(By.CSS_SELECTOR, ".status-tab-item .tab-badge")]
        lulus = (len(tab) >= 12 and len(angka) == len(tab)
                 and all(a.replace(".", "").isdigit() for a in angka))
        return lulus, "%d tab status; lencana angka valid=%s; contoh='%s'" % (
            len(tab), all(a.replace(".", "").isdigit() for a in angka),
            " ; ".join(" ".join(t.text.split()) for t in tab[:3]))

    uji("E-07", "Tab status alur surat tersedia dan berangka", "Positif",
        "Minimal 12 tab status, tiap tab punya lencana jumlah berupa angka", e07)

    def e08():
        driver.get(BASE + "/" + JALUR_DASHBOARD + "?status_filter=" + quote("Pekerjaan Selesai"))
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "table.table-modern tbody tr")) > 0)
        baris = baris_surat(driver)
        badge = badge_status(driver)
        sesuai = sum(1 for b in badge if "Pekerjaan Selesai" in b)
        aktif = driver.find_element(By.CSS_SELECTOR, ".status-tab-item.active").text
        lulus = len(baris) > 0 and sesuai == len(badge) == len(baris) and "PEKERJAAN SELESAI" in aktif.upper()
        return lulus, "%d baris; %d/%d berstatus 'Pekerjaan Selesai'; tab aktif='%s'" % (
            len(baris), sesuai, len(badge), " ".join(aktif.split()))

    uji("E-08", "Filter status alur menyaring daftar surat", "Positif",
        "Setelah filter 'Pekerjaan Selesai', semua baris berstatus tersebut dan tab aktif berubah", e08)

    def e09():
        driver.get(BASE + "/" + JALUR_DASHBOARD)
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "table.table-modern tbody tr")) > 0)
        total = len(baris_surat(driver))
        judul = " ".join(driver.find_element(
            By.CSS_SELECTOR, "table.table-modern tbody tr td:nth-child(2) div").text.split())
        kunci = " ".join(judul.split()[:3])
        driver.get(BASE + "/" + JALUR_DASHBOARD + "?q_search=" + quote(kunci))
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: d.execute_script("return document.readyState") in ("interactive", "complete"))
        time.sleep(1.0)
        hasil = baris_surat(driver)
        cocok = sum(1 for b in hasil if kunci.lower() in " ".join(b.text.split()).lower())
        lulus = 1 <= len(hasil) < total and cocok == len(hasil)
        return lulus, "kata kunci %d karakter -> %d baris dari %d; semua cocok=%s" % (
            len(kunci), len(hasil), total, cocok == len(hasil))

    uji("E-09", "Pencarian surat menyaring hasil sesuai kata kunci", "Positif",
        "Hasil pencarian lebih sedikit dari total dan setiap baris memuat kata kunci", e09)

    def e10():
        driver.get(BASE + "/" + JALUR_DASHBOARD + "?q_search=zzqqxx2026")
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: d.execute_script("return document.readyState") in ("interactive", "complete"))
        time.sleep(1.0)
        baris = baris_surat(driver)
        data_asli = len(badge_status(driver))
        teks = " ".join((driver.find_element(By.TAG_NAME, "body").text or "").split()).lower()
        ada_pesan = "tidak" in teks or "kosong" in teks or "belum ada" in teks
        lulus = data_asli == 0 and ada_pesan
        return lulus, "%d baris tampil, %d baris data (0 = kosong); pesan kosong tampil=%s" % (
            len(baris), data_asli, ada_pesan)

    uji("E-10", "Pencarian tanpa hasil ditangani tanpa galat", "Negatif",
        "Tidak ada baris yang ditampilkan dan halaman memberi keterangan kosong", e10)

    def e11():
        driver.get(BASE + "/" + JALUR_DASHBOARD)
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, "table.table-modern tbody tr")) > 0)
        jumlah_awal = len(baris_surat(driver))
        badge_awal = badge_status(driver)
        driver.execute_script(PEMANTAU_JS)
        driver.find_element(By.XPATH, "(//table[contains(@class,'table-modern')]//tbody/tr)[1]//button[contains(.,'Histori')]").click()
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: "active" in (d.find_element(By.ID, "modalDetail").get_attribute("class") or ""))
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: d.find_element(By.ID, "boxInfoSurat").text.strip() not in ("", "Memuat data..."))
        isi = " ".join(driver.find_element(By.ID, "boxInfoSurat").text.split())
        histori = driver.find_elements(By.CSS_SELECTOR, "#boxListHistori *")
        catatan = driver.execute_script("return window.__qalog || [];")
        metode = sorted(set(c.split(" ")[0] for c in catatan if "api_surat" in c))
        lulus = (len(isi) > 20 and len(histori) > 0 and all(m == "GET" for m in metode))
        return lulus, "info terisi %d karakter; elemen histori=%d; metode panggilan data=%s" % (
            len(isi), len(histori), "/".join(metode) if metode else "(tidak ada)")

    uji("E-11", "Pratinjau detail surat dapat dibuka secara read-only", "Positif",
        "Modal detail terisi info surat dan histori, dan data diambil hanya dengan metode GET", e11)

    def e12():
        jumlah_awal = len(baris_surat(driver))
        badge_awal = badge_status(driver)
        url_awal = driver.current_url
        driver.find_element(By.CSS_SELECTOR, "#modalDetail .btn-close-modal").click()
        time.sleep(0.6)
        kelas = driver.find_element(By.ID, "modalDetail").get_attribute("class") or ""
        lulus = ("active" not in kelas and driver.current_url == url_awal
                 and len(baris_surat(driver)) == jumlah_awal
                 and badge_status(driver) == badge_awal)
        return lulus, "modal tertutup=%s | jumlah baris tetap %d | status surat tidak berubah=%s" % (
            "active" not in kelas, len(baris_surat(driver)), badge_status(driver) == badge_awal)

    uji("E-12", "Menutup pratinjau tidak mengubah data surat", "Positif",
        "Modal tertutup, jumlah baris dan lencana status tetap sama, URL tidak berubah", e12)

    def e13():
        url_awal = driver.current_url
        badge_awal = badge_status(driver)
        driver.find_element(By.XPATH, "(//table[contains(@class,'table-modern')]//tbody/tr)[1]//button[contains(.,'Ubah Status')]").click()
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: "active" in (d.find_element(By.ID, "modalUbahStatus").get_attribute("class") or ""))
        opsi = driver.find_elements(By.CSS_SELECTOR, "#modalUbahStatus select[name='status_baru'] option")
        ada_simpan = len(driver.find_elements(By.CSS_SELECTOR, "#modalUbahStatus button[type='submit']")) > 0
        # Ditutup dengan BATAL: form tidak pernah dikirim, data tidak berubah.
        driver.find_element(By.CSS_SELECTOR, "#modalUbahStatus .btn-modern-secondary").click()
        time.sleep(0.6)
        kelas = driver.find_element(By.ID, "modalUbahStatus").get_attribute("class") or ""
        lulus = (len(opsi) > 0 and ada_simpan and "active" not in kelas
                 and driver.current_url == url_awal and badge_status(driver) == badge_awal)
        return lulus, "%d opsi status; tombol simpan ada=%s; modal ditutup tanpa submit=%s; status tidak berubah=%s" % (
            len(opsi), ada_simpan, "active" not in kelas, badge_status(driver) == badge_awal)

    uji("E-13", "Form ubah status hanya dibuka lalu dibatalkan (tanpa submit)", "Positif",
        "Modal ubah status terbuka dengan pilihan status, lalu ditutup BATAL tanpa perubahan data", e13)

    def e14():
        ms = waktu_respons(driver)
        return 0 < ms <= AMBANG_MUAT_MS, "responseEnd=%d ms (ambang %d ms)" % (ms, AMBANG_MUAT_MS)

    uji("E-14", "Waktu muat dashboard e-Surat masih wajar", "Positif",
        "Waktu respons dashboard <= %d ms" % AMBANG_MUAT_MS, e14)

    # Bukti: dashboard utuh pada keadaan awal. Nama pengguna dan nama pemohon diblur
    # agar data pribadi tidak tersimpan di berkas bukti.
    driver.get(BASE + "/" + JALUR_DASHBOARD)
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: len(d.find_elements(By.CSS_SELECTOR, "table.table-modern tbody tr")) > 0)
    driver.execute_script(
        "const s = document.createElement('style');"
        "s.textContent = '.nav-user-name,.user-badge{filter:blur(5px);}'"
        "  + '.card-welcome p{filter:blur(5px);}'"
        "  + 'table.table-modern tbody td:nth-child(2) span,'"
        "  + 'table.table-modern tbody td:nth-child(5) div{filter:blur(4px);}';"
        "document.head.appendChild(s);")
    driver.execute_script(
        "const t = document.querySelector('.navbar-pu'); if (t) t.style.position = 'static';")
    time.sleep(0.6)
    jalur_bukti = os.path.join(DIREKTORI, BERKAS_BUKTI)
    driver.save_screenshot(jalur_bukti)
    driver.quit()

    lulus = sum(1 for h in HASIL if h["status"] == "PASS")
    gagal = len(HASIL) - lulus
    total_s = round(time.time() - mulai_total, 1)
    print("-" * 78)
    print("RINGKASAN %s : %d kasus | %d PASS | %d FAIL | %.1f s"
          % (FITUR, len(HASIL), lulus, gagal, total_s))
    print("Screenshot : %s (%.0f KB)" % (BERKAS_BUKTI, os.path.getsize(jalur_bukti) / 1024))
    print("RINGKASAN_JSON " + json.dumps({
        "fitur": FITUR, "berkas": os.path.basename(__file__), "total": len(HASIL),
        "pass": lulus, "fail": gagal, "durasi_total_s": total_s,
        "bukti": BERKAS_BUKTI, "kasus": HASIL,
    }, ensure_ascii=False))
    return 0 if gagal == 0 else 1


def buka_login_saja(driver):
    """E-01: buka dashboard tanpa sesi, pastikan diarahkan ke form login."""
    driver.delete_all_cookies()
    driver.get(BASE + "/" + JALUR_DASHBOARD)
    tunggu_siap(driver)
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: len(d.find_elements(By.NAME, "identitas")) > 0
        or "sso/login.php" in d.current_url)
    return "sso/login.php" in driver.current_url


if __name__ == "__main__":
    sys.exit(main())
