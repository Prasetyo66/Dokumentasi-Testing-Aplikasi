#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pengujian otomatis black-box (Selenium) - Fitur Login Pegawai SSO.

Objek uji : https://www.balaipensi.my.id/sso/login.php
Acuan     : ISO/IEC 25002:2024 - SQuaRE, Quality model overview and usage
            (quality model, quality measure, serta verification dan validation).

Seluruh skenario bersifat NEGATIF dan memakai data uji SINTETIS
("qa_dummy_user_2026"). Tidak ada akun asli, tidak ada kredensial rahasia,
dan tidak ada data yang diubah di server.

Jalankan: python -B test_fitur_login.py
Bukti    : bukti_fitur_login.png (satu folder dengan skrip ini)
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
JALUR_LOGIN = "sso/login.php"
FITUR = "Login Pegawai SSO (/sso/login.php)"
BERKAS_BUKTI = "bukti_fitur_login.png"
AMBANG_MUAT_MS = 6000
TIMEOUT = 30

DUMMY_IDENTITAS = "qa_dummy_user_2026"
DUMMY_SANDI = "Salah#2026"
MUATAN_SQLI = "' OR '1'='1"
MUATAN_XSS = "<script>alert(1)</script>"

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


def buka_login(driver):
    mulai = time.time()
    driver.get(BASE + "/" + JALUR_LOGIN)
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: len(d.find_elements(By.NAME, "identitas")) > 0)
    return round((time.time() - mulai) * 1000)


def waktu_respons(driver):
    try:
        return int(driver.execute_script(
            "const n = performance.getEntriesByType('navigation')[0];"
            "return n ? Math.round(n.responseEnd) : 0;"))
    except WebDriverException:
        return 0


def isi_form(driver, identitas, sandi):
    bidang_id = driver.find_element(By.NAME, "identitas")
    bidang_id.clear()
    bidang_id.send_keys(identitas)
    bidang_pw = driver.find_element(By.NAME, "password")
    bidang_pw.clear()
    bidang_pw.send_keys(sandi)


def kirim_form(driver):
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()


def tunggu_tanggapan(driver):
    """Menunggu halaman login kembali tampil setelah POST (baik sukses maupun gagal)."""
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: d.execute_script("return document.readyState") in ("interactive", "complete"))
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: len(d.find_elements(By.NAME, "identitas")) > 0)


def masih_di_login(driver):
    """True bila sesi tidak terbentuk: yang tampil masih form login SSO."""
    return (len(driver.find_elements(By.NAME, "identitas")) > 0
            and "sso/login.php" in driver.current_url)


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

    ms_awal = buka_login(driver)
    waktu_awal = waktu_respons(driver)
    print("Browser  : Edge %s (headless)" % driver.capabilities.get("browserVersion"))
    print("Muat awal: %d ms | responseEnd: %d ms | data uji: sintetis" % (ms_awal, waktu_awal))
    print("-" * 78)

    uji("L-01", "Halaman login SSO tampil", "Positif",
        "Title memuat 'Single Sign-On' dan ada heading portal",
        lambda: (
            "Single Sign-On" in driver.title
            and "SINGLE SIGN-ON" in driver.find_element(By.CSS_SELECTOR, ".sso-header h1").text.upper(),
            "title='%s'" % driver.title,
        ))

    def l02():
        id_el = driver.find_element(By.NAME, "identitas")
        pw_el = driver.find_element(By.NAME, "password")
        aksi = driver.find_element(By.TAG_NAME, "form").get_attribute("action") or ""
        lulus = (id_el.get_attribute("type") == "text"
                 and pw_el.get_attribute("type") == "password"
                 and id_el.get_attribute("required") == "true"
                 and pw_el.get_attribute("required") == "true"
                 and aksi.endswith("login.php"))
        return lulus, "identitas=%s required=%s | password=%s required=%s | action='%s'" % (
            id_el.get_attribute("type"), id_el.get_attribute("required"),
            pw_el.get_attribute("type"), pw_el.get_attribute("required"), aksi)

    uji("L-02", "Struktur field login sesuai kontrak", "Positif",
        "Field identitas (text) dan password (password) wajib diisi, action ke login.php", l02)

    def l03():
        url_awal = driver.current_url
        kirim_form(driver)
        time.sleep(1.5)
        sah = driver.execute_script(
            "const f = document.querySelector('form'); return f ? f.checkValidity() : true;")
        lulus = (driver.current_url == url_awal) and sah is False
        return lulus, "url tetap=%s | form valid=%s (validasi klien menahan submit)" % (
            driver.current_url == url_awal, sah)

    uji("L-03", "Submit kosong ditahan validasi klien", "Negatif",
        "Form tidak terkirim dan tetap di halaman login", l03)

    def l04():
        buka_login(driver)
        isi_form(driver, DUMMY_IDENTITAS, DUMMY_SANDI)
        kirim_form(driver)
        tunggu_tanggapan(driver)
        pesan = [e.text.strip() for e in driver.find_elements(By.CSS_SELECTOR, ".alert-err")]
        lulus = masih_di_login(driver) and len(pesan) > 0
        return lulus, "pesan='%s' | url='%s'" % (
            pesan[0][:80] if pesan else "(tidak ada)", driver.current_url)

    uji("L-04", "Kredensial dummy ditolak dengan pesan galat", "Negatif",
        "Tetap di halaman login dan muncul pesan kredensial tidak sesuai", l04)

    def l05():
        buka_login(driver)
        isi_form(driver, DUMMY_IDENTITAS, DUMMY_SANDI + "x")
        kirim_form(driver)
        tunggu_tanggapan(driver)
        driver.get(BASE + "/sso/portal.php")
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: d.execute_script("return document.readyState") in ("interactive", "complete"))
        lulus = len(driver.find_elements(By.NAME, "identitas")) > 0
        return lulus, "akses /sso/portal.php setelah gagal login -> '%s'" % driver.title

    uji("L-05", "Percobaan login gagal tidak membentuk sesi", "Negatif",
        "Membuka /sso/portal.php tetap diarahkan ke form login", l05)

    def l06():
        buka_login(driver)
        isi_form(driver, MUATAN_SQLI, "x")
        kirim_form(driver)
        tunggu_tanggapan(driver)
        lulus = masih_di_login(driver)
        return lulus, "setelah muatan SQLi: url='%s' | form login tampil=%s" % (
            driver.current_url, lulus)

    uji("L-06", "Muatan SQL injection tidak meloloskan autentikasi", "Negatif",
        "Login tetap gagal dan form login masih tampil", l06)

    def l07():
        buka_login(driver)
        isi_form(driver, MUATAN_XSS, "x")
        kirim_form(driver)
        tunggu_tanggapan(driver)
        mentah = MUATAN_XSS in driver.page_source
        lulus = masih_di_login(driver) and not mentah
        return lulus, "payload tercermin mentah=%s | url='%s'" % (mentah, driver.current_url)

    uji("L-07", "Muatan XSS tidak dieksekusi/tercermin mentah", "Negatif",
        "Tidak ada alert dan payload tidak muncul sebagai tag <script>", l07)

    def l08():
        driver.delete_all_cookies()
        driver.get(BASE + "/sso/portal.php")
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: d.execute_script("return document.readyState") in ("interactive", "complete"))
        lulus = len(driver.find_elements(By.NAME, "identitas")) > 0
        return lulus, "tanpa sesi -> url='%s' | title='%s'" % (driver.current_url, driver.title)

    uji("L-08", "Halaman portal tidak dapat diakses tanpa sesi", "Negatif",
        "Akses langsung /sso/portal.php diarahkan ke form login", l08)

    def l09():
        driver.get(BASE + "/sso/logout.php")
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: d.execute_script("return document.readyState") in ("interactive", "complete"))
        lulus = len(driver.find_elements(By.NAME, "identitas")) > 0
        return lulus, "logout tanpa sesi -> '%s'" % driver.title

    uji("L-09", "Logout tanpa sesi tidak membuka akses", "Negatif",
        "Halaman logout berakhir pada form login, bukan area terautentikasi", l09)

    def l10():
        buka_login(driver)
        ms = waktu_respons(driver)
        return 0 < ms <= AMBANG_MUAT_MS, "responseEnd=%d ms (ambang %d ms)" % (ms, AMBANG_MUAT_MS)

    uji("L-10", "Waktu muat halaman login masih wajar", "Positif",
        "Waktu respons halaman login <= %d ms" % AMBANG_MUAT_MS, l10)

    buka_login(driver)
    isi_form(driver, DUMMY_IDENTITAS, DUMMY_SANDI)
    kirim_form(driver)
    tunggu_tanggapan(driver)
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
