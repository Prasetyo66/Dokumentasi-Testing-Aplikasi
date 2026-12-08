#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pengujian otomatis black-box (Selenium) - Fitur Penilaian Pelayanan (/yanlik/).

Objek uji : https://www.balaipensi.my.id/yanlik/
Acuan     : ISO/IEC 25002:2024 - SQuaRE, Quality model overview and usage
            (quality model, quality measure, quality evaluation).

Pengujian hanya mengamati form dan validasi sisi klien. TIDAK ada penilaian
yang dikirim/disimpan ke server, sehingga tidak ada data produksi yang berubah.
Nama petugas pada halaman tidak disalin ke skrip maupun ke keluaran pengujian.

Jalankan: python -B test_fitur_yanlik.py
Bukti    : bukti_fitur_yanlik.png (satu folder dengan skrip ini)
"""

import json
import os
import sys
import time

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
JALUR = "yanlik/"
FITUR = "Penilaian Pelayanan (/yanlik/)"
BERKAS_BUKTI = "bukti_fitur_yanlik.png"
AMBANG_MUAT_MS = 6000
TIMEOUT = 30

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
        "--window-size=1280,900",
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


def buka(driver):
    mulai = time.time()
    driver.get(BASE + "/" + JALUR)
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: len(d.find_elements(By.CSS_SELECTOR, "#formSurvey")) > 0)
    return round((time.time() - mulai) * 1000)


def waktu_respons(driver):
    try:
        return int(driver.execute_script(
            "const n = performance.getEntriesByType('navigation')[0];"
            "return n ? Math.round(n.responseEnd) : 0;"))
    except WebDriverException:
        return 0


def nilai_css(driver, pemilih, properti):
    return driver.execute_script(
        "const e = document.querySelector(arguments[0]);"
        "return e ? getComputedStyle(e)[arguments[1]] : 'tidak-ada';", pemilih, properti)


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
    mulai_total = time.time()
    driver = buat_driver()
    driver.set_page_load_timeout(60)

    ms_awal = buka(driver)
    waktu_awal = waktu_respons(driver)
    print("Browser  : Edge %s (headless)" % driver.capabilities.get("browserVersion"))
    print("Muat awal: %d ms | responseEnd: %d ms" % (ms_awal, waktu_awal))
    print("-" * 78)

    uji("Y-01", "Halaman penilaian pelayanan tampil", "Positif",
        "Title memuat 'Penilaian Pelanggan' dan identitas instansi tampil",
        lambda: (
            "Penilaian Pelanggan" in driver.title
            and "KEMENTERIAN PEKERJAAN UMUM" in driver.find_element(
                By.CSS_SELECTOR, ".header-instansi h2").text.upper()
            and "Layanan Kepuasan Masyarakat" in driver.find_element(
                By.CSS_SELECTOR, ".header-instansi h4").text,
            "title='%s'" % driver.title,
        ))

    def y02():
        form = driver.find_element(By.CSS_SELECTOR, "#formSurvey")
        tombol = driver.find_element(By.CSS_SELECTOR, "button[name='simpan']")
        metode = (form.get_attribute("method") or "").upper()
        lulus = metode == "POST" and "SIMPAN PENILAIAN" in tombol.text.upper()
        return lulus, "method=%s | tombol='%s'" % (metode, tombol.text.strip())

    uji("Y-02", "Form penilaian dan tombol simpan tersedia", "Positif",
        "Form menggunakan POST dan tombol 'SIMPAN PENILAIAN' ada", y02)

    def y03():
        kartu = driver.find_elements(By.CSS_SELECTOR, ".karyawan-item")
        total = len(kartu)
        radio_wajib = 0
        gambar_terisi = 0
        nama_terisi = 0
        for k in kartu:
            radio = k.find_element(By.CSS_SELECTOR, "input.select-karyawan")
            if radio.get_attribute("required") == "true":
                radio_wajib += 1
            gambar = k.find_element(By.CSS_SELECTOR, "img")
            if (gambar.get_attribute("src") or "").strip() and (gambar.get_attribute("alt") or "").strip():
                gambar_terisi += 1
            if k.find_element(By.CSS_SELECTOR, ".karyawan-card p").text.strip():
                nama_terisi += 1
        lulus = total > 0 and radio_wajib == total and gambar_terisi == total and nama_terisi == total
        return lulus, "%d kartu petugas | radio wajib=%d | gambar+alt valid=%d | label nama=%d" % (
            total, radio_wajib, gambar_terisi, nama_terisi)

    uji("Y-03", "Kartu petugas lengkap dan dapat dipilih", "Positif",
        "Setiap kartu punya radio wajib, gambar dengan alt, dan label nama", y03)

    def y04():
        opsi = driver.find_elements(By.CSS_SELECTOR, ".options input[name='kepuasan']")
        nilai = [o.get_attribute("value") for o in opsi]
        diharapkan = ["Puas", "Cukup Puas", "Kurang Puas", "Tidak Puas"]
        lulus = nilai == diharapkan
        return lulus, "%d opsi: %s" % (len(nilai), " / ".join(nilai))

    uji("Y-04", "Empat opsi tingkat kepuasan tersedia", "Positif",
        "Opsi Puas, Cukup Puas, Kurang Puas, Tidak Puas berurutan", y04)

    def y05():
        url_awal = driver.current_url
        driver.find_element(By.CSS_SELECTOR, "button[name='simpan']").click()
        time.sleep(1.5)
        sah = driver.execute_script(
            "const f = document.querySelector('#formSurvey'); return f ? f.checkValidity() : true;")
        lulus = driver.current_url == url_awal and sah is False
        return lulus, "url tetap=%s | form valid=%s | tidak ada data terkirim" % (
            driver.current_url == url_awal, sah)

    uji("Y-05", "Submit tanpa isian ditahan validasi klien", "Negatif",
        "Form tidak terkirim dan tetap di /yanlik/", y05)

    def y06():
        buka(driver)
        bidang = driver.find_element(By.ID, "cari_nama")
        bidang.send_keys("qa")
        time.sleep(1.5)
        tampil = nilai_css(driver, "#res_pegawai", "display")
        lulus = tampil == "none"
        return lulus, "kata kunci 2 karakter -> dropdown='%s'" % tampil

    uji("Y-06", "Kata kunci kurang dari 3 karakter tidak memicu saran", "Negatif",
        "Dropdown saran tetap tersembunyi", y06)

    def y07():
        buka(driver)
        bidang = driver.find_element(By.ID, "cari_nama")
        bidang.send_keys("zzzqqq")
        # Label dirender huruf kapital oleh CSS (text-transform), jadi dibandingkan case-insensitive.
        WebDriverWait(driver, 20).until(
            lambda d: "ketik manual" in d.find_element(By.ID, "label_nip").text.lower())
        tampil = nilai_css(driver, "#res_pegawai", "display")
        label = driver.find_element(By.ID, "label_nip").text.strip()
        lulus = tampil == "none" and "ketik manual" in label.lower()
        return lulus, "dropdown='%s' | label NIP='%s'" % (tampil, label)

    uji("Y-07", "Kata kunci tanpa hasil ditangani tanpa galat", "Negatif",
        "Dropdown tertutup dan NIP beralih ke mode input manual", y07)

    def y08():
        bidang = driver.find_element(By.ID, "nip_penilai")
        bidang.clear()
        bidang.send_keys("abcdef")
        nilai = bidang.get_attribute("value")
        sah = driver.execute_script("return document.getElementById('nip_penilai').checkValidity();")
        lulus = (nilai != "abcdef") or (sah is False)
        return lulus, "nilai='%s' | valid menurut form=%s" % (nilai, sah)

    uji("Y-08", "NIP menolak karakter non-numerik", "Negatif",
        "Field NIP menandai/menolak masukan non-digit", y08)

    def y09():
        driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
            "width": 390, "height": 844, "deviceScaleFactor": 2, "mobile": True})
        buka(driver)
        lebar_dok = driver.execute_script(
            "return Math.max(document.documentElement.scrollWidth, document.body.scrollWidth);")
        lebar_view = driver.execute_script("return window.innerWidth;")
        driver.execute_cdp_cmd("Emulation.clearDeviceMetricsOverride", {})
        lulus = lebar_dok <= lebar_view + 2
        return lulus, "scrollWidth=%d px vs viewport=%d px" % (lebar_dok, lebar_view)

    uji("Y-09", "Form tetap rapi di layar ponsel", "Positif",
        "Tidak ada scroll horizontal pada viewport 390x844", y09)

    def y10():
        mulai = time.time()
        try:
            buka(driver)
        except Exception as galat:
            return False, "halaman tidak selesai dimuat dalam %.1f s (%s)" % (
                time.time() - mulai, type(galat).__name__)
        ms = waktu_respons(driver)
        return 0 < ms <= AMBANG_MUAT_MS, "responseEnd=%d ms (ambang %d ms), total %.1f s" % (
            ms, AMBANG_MUAT_MS, time.time() - mulai)

    uji("Y-10", "Waktu muat halaman penilaian masih wajar", "Positif",
        "Waktu respons halaman <= %d ms" % AMBANG_MUAT_MS, y10)

    # Bukti diambil pada bagian penilaian. Daftar petugas diblur lebih dulu supaya foto
    # dan nama petugas (data pribadi) tidak dapat dibaca pada berkas bukti.
    buka(driver)
    driver.execute_script(
        "document.querySelectorAll('.grid-karyawan').forEach(function (el) {"
        "  el.style.filter = 'blur(14px)';"
        "  el.style.opacity = '0.55';"
        "});")
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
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


if __name__ == "__main__":
    sys.exit(main())
