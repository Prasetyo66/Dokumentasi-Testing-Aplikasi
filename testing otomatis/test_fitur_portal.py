#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pengujian otomatis black-box (Selenium) - Fitur Portal Beranda.

Objek uji : https://www.balaipensi.my.id/  (halaman publik "/")
Acuan     : ISO/IEC 25002:2024 - SQuaRE, Quality model overview and usage
            (quality model, quality characteristic, quality measure, verification/validation).

Sifat pengujian: black-box, hanya mengamati perilaku antarmuka yang tampak
(title, elemen, navigasi, waktu respons). Tidak ada data yang diubah.

Jalankan: python -B test_fitur_portal.py
Bukti    : bukti_fitur_portal.png (satu folder dengan skrip ini)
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
FITUR = "Portal Beranda (/)"
BERKAS_BUKTI = "bukti_fitur_portal.png"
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
    """Membuka Edge headless. Strategi 'eager' dipakai karena aset statis situs lambat."""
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


def buka(driver, jalur=""):
    mulai = time.time()
    driver.get(BASE + "/" + jalur)
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: d.execute_script("return document.readyState") in ("interactive", "complete")
    )
    return round((time.time() - mulai) * 1000)


def waktu_respons(driver):
    try:
        return int(driver.execute_script(
            "const n = performance.getEntriesByType('navigation')[0];"
            "return n ? Math.round(n.responseEnd) : 0;"
        ))
    except WebDriverException:
        return 0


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
    print("Viewport : 1280x900 | Muat awal: %d ms | responseEnd: %d ms" % (ms_awal, waktu_awal))
    print("-" * 78)

    uji("P-01", "Judul halaman beranda sesuai", "Positif",
        "Title memuat 'Portal Layanan Terpadu'",
        lambda: (
            "Portal Layanan Terpadu" in driver.title,
            "title='%s'" % driver.title,
        ))

    def p02():
        merek = driver.find_element(By.CSS_SELECTOR, ".nav-brand").text.replace("\n", " ").strip()
        judul = driver.find_element(By.TAG_NAME, "h1").text.strip()
        lulus = "PORTAL LAYANAN TERPADU" in merek.upper() and len(judul) > 0
        return lulus, "merek='%s' | h1='%s'" % (merek[:60], judul[:60])

    uji("P-02", "Identitas portal tampil (merek + heading)", "Positif",
        "Navbar memuat 'PORTAL LAYANAN TERPADU' dan ada heading h1", p02)

    def p03():
        kartu = driver.find_elements(By.CSS_SELECTOR, ".pub-card")
        judul = [k.find_element(By.CSS_SELECTOR, ".pub-title").text.strip() for k in kartu]
        lulus = len(kartu) == 2 and "Penilaian Pelayanan" in judul \
            and "Survey Kepuasan Masyarakat" in judul
        return lulus, "%d kartu: %s" % (len(kartu), " / ".join(judul))

    uji("P-03", "Dua kartu layanan publik tampil", "Positif",
        "Tepat 2 kartu: Penilaian Pelayanan dan Survey Kepuasan Masyarakat", p03)

    def p04():
        kartu = driver.find_elements(By.CSS_SELECTOR, ".pub-card")
        rincian = []
        lulus = len(kartu) == 2
        for k in kartu:
            lencana = k.find_element(By.CSS_SELECTOR, ".badge-publik").text.strip()
            ajakan = k.find_element(By.CSS_SELECTOR, ".link-buka").text.strip()
            panah = len(k.find_elements(By.CSS_SELECTOR, ".pub-arrow"))
            rincian.append("%s|%s|panah=%d" % (lencana, ajakan, panah))
            lulus = lulus and lencana.upper() == "AKSES PUBLIK" and len(ajakan) > 0 and panah == 1
        return lulus, " ; ".join(rincian)

    uji("P-04", "Kelengkapan elemen tiap kartu layanan", "Positif",
        "Setiap kartu punya lencana AKSES PUBLIK, teks 'Buka Layanan', dan panah", p04)

    def p05():
        tombol = driver.find_element(By.CSS_SELECTOR, "a.btn-sso-gold")
        teks = tombol.text.strip()
        href = tombol.get_attribute("href") or ""
        lulus = "Login Pegawai" in teks and href.endswith("/sso/login.php")
        return lulus, "teks='%s' | href='%s'" % (teks, href)

    uji("P-05", "Tombol Login Pegawai (SSO) tersedia", "Positif",
        "Teks memuat 'Login Pegawai' dan href berakhir /sso/login.php", p05)

    def p06():
        driver.find_element(By.CSS_SELECTOR, "a.btn-sso-gold").click()
        WebDriverWait(driver, TIMEOUT).until(lambda d: "/sso/login.php" in d.current_url)
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: len(d.find_elements(By.NAME, "identitas")) > 0)
        lulus = "Single Sign-On" in driver.title and "sso/login.php" in driver.current_url
        return lulus, "url='%s' | title='%s'" % (driver.current_url, driver.title)

    uji("P-06", "Navigasi tombol SSO menuju halaman login", "Positif",
        "Berpindah ke /sso/login.php dan form login muncul", p06)

    def p07():
        buka(driver)
        ms = waktu_respons(driver)
        return ms > 0 and ms <= AMBANG_MUAT_MS, \
            "responseEnd=%d ms (ambang %d ms)" % (ms, AMBANG_MUAT_MS)

    uji("P-07", "Waktu muat beranda masih wajar", "Positif",
        "Waktu respons halaman <= %d ms" % AMBANG_MUAT_MS, p07)

    def p08():
        buka(driver, "login.php")
        form_login = len(driver.find_elements(By.NAME, "identitas"))
        teks = driver.find_element(By.TAG_NAME, "body").text.strip()
        tautan_sso = len(driver.find_elements(By.CSS_SELECTOR, "a.btn-sso-gold"))
        lulus = form_login == 0 and tautan_sso == 0
        return lulus, "form login=%d | isi halaman='%s'" % (form_login, teks[:70])

    uji("P-08", "URL lama /login.php tidak menyajikan form login", "Negatif",
        "Tidak ada field identitas maupun form login pada URL lama", p08)

    def p09():
        driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
            "width": 390, "height": 844, "deviceScaleFactor": 2, "mobile": True})
        buka(driver)
        lebar_dok = driver.execute_script(
            "return Math.max(document.documentElement.scrollWidth, document.body.scrollWidth);")
        lebar_view = driver.execute_script("return window.innerWidth;")
        driver.execute_cdp_cmd("Emulation.clearDeviceMetricsOverride", {})
        lulus = lebar_dok <= lebar_view + 2
        return lulus, "scrollWidth=%d px vs viewport=%d px" % (lebar_dok, lebar_view)

    uji("P-09", "Tata letak beranda tidak melebar di layar ponsel", "Positif",
        "Tidak ada scroll horizontal pada viewport 390x844", p09)

    buka(driver)
    driver.execute_script("document.querySelector('.pub-grid').scrollIntoView({block:'center'});")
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
