#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pengujian otomatis black-box (Selenium) - Fitur Navigasi Survey Kepuasan Masyarakat.

Objek uji : kartu "Survey Kepuasan Masyarakat" pada https://www.balaipensi.my.id/
Acuan     : ISO/IEC 25002:2024 - SQuaRE, Quality model overview and usage
            (quality model, quality measure, functional suitability & reliability
             sebagai atribut yang diamati pada antarmuka).

Pengujian tidak mengisi atau mengirim survei apa pun; hanya memeriksa perilaku
navigasi (href, target, tab baru, dan keterjangkauan tujuan).

Jalankan: python -B test_fitur_survei.py
Bukti    : bukti_fitur_survei.png (satu folder dengan skrip ini)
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
FITUR = "Navigasi Survey Kepuasan Masyarakat"
BERKAS_BUKTI = "bukti_fitur_survei.png"
URL_SURVEI = "https://link-survey-skm.com"
URL_YANLIK = "https://link-penilaian-pelayanan.com"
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

TAB_BARU = {"handle": None}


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


def buka(driver, jalur=""):
    mulai = time.time()
    driver.get(BASE + "/" + jalur)
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: d.execute_script("return document.readyState") in ("interactive", "complete"))
    return round((time.time() - mulai) * 1000)


def waktu_respons(driver):
    try:
        return int(driver.execute_script(
            "const n = performance.getEntriesByType('navigation')[0];"
            "return n ? Math.round(n.responseEnd) : 0;"))
    except WebDriverException:
        return 0


def kartu_berjudul(driver, judul):
    for k in driver.find_elements(By.CSS_SELECTOR, ".pub-card"):
        if k.find_element(By.CSS_SELECTOR, ".pub-title").text.strip() == judul:
            return k
    raise LookupError("kartu '%s' tidak ditemukan" % judul)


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

    uji("S-01", "Kartu Survey Kepuasan Masyarakat tersedia", "Positif",
        "Kartu berjudul 'Survey Kepuasan Masyarakat' ada di beranda",
        lambda: (
            kartu_berjudul(driver, "Survey Kepuasan Masyarakat") is not None,
            "kartu ditemukan, deskripsi: '%s'" % kartu_berjudul(
                driver, "Survey Kepuasan Masyarakat"
            ).find_element(By.CSS_SELECTOR, ".pub-desc").text.strip()[:70],
        ))

    def s02():
        kartu = kartu_berjudul(driver, "Survey Kepuasan Masyarakat")
        href = kartu.get_attribute("href") or ""
        target = kartu.get_attribute("target") or ""
        lulus = href.rstrip("/") == URL_SURVEI and target == "_blank"
        return lulus, "href='%s' | target='%s'" % (href, target)

    uji("S-02", "Tautan survei mengarah ke layanan yang benar", "Positif",
        "href=%s dan dibuka pada tab baru (target=_blank)" % URL_SURVEI, s02)

    def s03():
        awal = driver.window_handles
        kartu_berjudul(driver, "Survey Kepuasan Masyarakat").click()
        WebDriverWait(driver, TIMEOUT).until(lambda d: len(d.window_handles) > len(awal))
        baru = [h for h in driver.window_handles if h not in awal][0]
        driver.switch_to.window(baru)
        TAB_BARU["handle"] = baru
        WebDriverWait(driver, TIMEOUT).until(
            lambda d: d.current_url.startswith(("http", "chrome-error")))
        lulus = driver.current_url.startswith(URL_SURVEI)
        return lulus, "tab baru dibuka: '%s'" % driver.current_url[:70]

    uji("S-03", "Klik kartu membuka layanan pada tab terpisah", "Positif",
        "Tab baru terbuka dengan URL %s" % URL_SURVEI, s03)

    def s04():
        pesan = ""
        terjelaskan = False
        try:
            WebDriverWait(driver, 25).until(
                lambda d: d.execute_script(
                    "return document.readyState") in ("interactive", "complete"))
            judul = driver.title
            isi = driver.execute_script(
                "return document.body ? document.body.innerText.slice(0, 300) : '';") or ""
            url = driver.current_url
            ada_form = len(driver.find_elements(By.TAG_NAME, "form"))
            penanda_galat = ("ERR_" in isi or "tidak dapat" in isi.lower()
                             or "can't be reached" in isi.lower()
                             or "dns" in isi.lower() or "server ip" in isi.lower())
            terjelaskan = (not isi.strip()) or penanda_galat or ada_form == 0 and "chrome-error" in url
            pesan = "url='%s' | judul='%s' | isi='%s'" % (
                url[:60], judul[:40], isi.strip().replace("\n", " ")[:90])
        except WebDriverException as galat:
            terjelaskan = True
            pesan = "navigasi gagal: %s" % str(galat).splitlines()[0][:130]
        return terjelaskan, pesan

    uji("S-04", "Tujuan survei yang tidak terjangkau ditangani browser", "Negatif",
        "Halaman tujuan gagal dimuat dan tidak ada form survei yang terbuka", s04)

    if TAB_BARU["handle"]:
        try:
            driver.close()
        except WebDriverException:
            pass
        driver.switch_to.window(driver.window_handles[0])
        TAB_BARU["handle"] = None

    def s05():
        buka(driver, "survei.php")
        bidang = len(driver.find_elements(By.NAME, "kepuasan"))
        tombol = len(driver.find_elements(By.CSS_SELECTOR, "button[name='simpan']"))
        lulus = bidang == 0 and tombol == 0
        return lulus, "field kepuasan=%d | tombol simpan=%d | isi='%s'" % (
            bidang, tombol, driver.find_element(By.TAG_NAME, "body").text.strip()[:60])

    uji("S-05", "Rute alternatif /survei.php tidak menyediakan form", "Negatif",
        "Tidak ada form survei pada URL tersebut", s05)

    def s06():
        buka(driver)
        kartu_yanlik = kartu_berjudul(driver, "Penilaian Pelayanan")
        kartu_survei = kartu_berjudul(driver, "Survey Kepuasan Masyarakat")
        href_yanlik = (kartu_yanlik.get_attribute("href") or "").rstrip("/")
        href_survei = (kartu_survei.get_attribute("href") or "").rstrip("/")
        lulus = (href_yanlik == URL_YANLIK and href_survei == URL_SURVEI
                 and href_yanlik != href_survei)
        return lulus, "penilaian='%s' | survei='%s'" % (href_yanlik, href_survei)

    uji("S-06", "Tautan antar kartu layanan tidak tertukar", "Positif",
        "Kartu Penilaian Pelayanan dan Survey Kepuasan Masyarakat punya tujuan berbeda", s06)

    def s07():
        kartu = driver.find_elements(By.CSS_SELECTOR, ".pub-card")
        lulus = len(kartu) == 2
        rincian = []
        for k in kartu:
            deskripsi = k.find_element(By.CSS_SELECTOR, ".pub-desc").text.strip()
            panah = len(k.find_elements(By.CSS_SELECTOR, ".pub-arrow"))
            rincian.append("deskripsi=%d karakter, panah=%d" % (len(deskripsi), panah))
            lulus = lulus and len(deskripsi) > 20 and panah == 1
        return lulus, " ; ".join(rincian)

    uji("S-07", "Setiap kartu punya deskripsi dan penanda tautan", "Positif",
        "Deskripsi tidak kosong dan ada penanda panah pada tiap kartu", s07)

    def s08():
        buka(driver)
        ms = waktu_respons(driver)
        return 0 < ms <= AMBANG_MUAT_MS, "responseEnd=%d ms (ambang %d ms)" % (ms, AMBANG_MUAT_MS)

    uji("S-08", "Waktu muat beranda sebelum navigasi masih wajar", "Positif",
        "Waktu respons halaman <= %d ms" % AMBANG_MUAT_MS, s08)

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
