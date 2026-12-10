#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Pengujian responsivitas otomatis (Selenium) - Dashboard e-Surat / SPA (READ-ONLY).

Objek uji : https://www.balaipensi.my.id/esurat/dashboard.php
Acuan     : ISO/IEC 25002:2024 - SQuaRE, Quality model overview and usage
            (quality property -> QME -> quality measure; interaction capability
             dan performance efficiency sebagai atribut yang diukur).

Tiga viewport diuji sesuai permintaan:
  Desktop 1366x768 | Tablet 768x1024 | Mobile 375x812

Yang diverifikasi pada setiap viewport:
  1. Tidak ada overflow horizontal (scrollWidth <= clientWidth).
  2. Navbar (merek, menu, tombol keluar) terlihat di dalam viewport dan
     tidak saling bertumpuk.
  3. Tabel daftar surat tetap terlihat dengan 6 kolom terbaca di dalam
     wadah .table-responsive (gulir tabel, bukan gulir halaman).
  4. Menu tetap dapat diklik dan form pencarian tidak meluber.

Pengujian hanya membaca tampilan; tidak ada data surat yang diubah.

Jalankan: ESURAT_USER=... ESURAT_PASS=... python -B test_responsif_esurat.py
Bukti    : bukti_esurat_desktop.png, bukti_esurat_tablet.png, bukti_esurat_mobile.png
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
JALUR_LOGIN = "sso/login.php?redirect=esurat"
JALUR_DASHBOARD = "esurat/dashboard.php"
FITUR = "Responsivitas e-Surat (3 viewport)"
TIMEOUT = 40

USER = os.getenv("ESURAT_USER", "MASUKKAN_USER")
PASS = os.getenv("ESURAT_PASS", "MASUKKAN_PASS")

VIEWPORT = [
    ("Desktop", 1366, 768, False, "bukti_esurat_desktop.png"),
    ("Tablet", 768, 1024, False, "bukti_esurat_tablet.png"),
    ("Mobile", 375, 812, True, "bukti_esurat_mobile.png"),
]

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

PEMANTAU_LAYOUT = """
return (function () {
    const r = (sel) => {
        const e = document.querySelector(sel);
        if (!e) return null;
        const b = e.getBoundingClientRect();
        const cs = getComputedStyle(e);
        return { kiri: Math.round(b.left), atas: Math.round(b.top),
                 lebar: Math.round(b.width), tinggi: Math.round(b.height),
                 kanan: Math.round(b.right), tampil: cs.display !== 'none' && cs.visibility !== 'hidden' };
    };
    const doc = document.documentElement;
    const th = Array.from(document.querySelectorAll('table.table-modern thead th'));
    const wadah = document.querySelector('.table-responsive');
    return {
        iw: window.innerWidth, cw: doc.clientWidth,
        sw: Math.max(doc.scrollWidth, document.body.scrollWidth),
        halamanCw: doc.clientWidth,
        merek: r('.nav-brand'), menu: r('.nav-menu'), pengguna: r('.nav-user-area'),
        aktif: r('.nav-link.active'), keluar: r('a.btn-logout'),
        tabel: r('table.table-modern'), wadahTabel: wadah ? {
            lebar: Math.round(wadah.getBoundingClientRect().width),
            clientWidth: wadah.clientWidth, scrollWidth: wadah.scrollWidth,
            overflowX: getComputedStyle(wadah).overflowX,
            tampil: getComputedStyle(wadah).display !== 'none'
        } : null,
        judulTabel: (document.querySelector('.card-title-modern') || {}).textContent || '',
        kolom: th.map(function (e) {
            const b = e.getBoundingClientRect();
            return { teks: (e.textContent || '').trim(), lebar: Math.round(b.width),
                     tinggi: Math.round(b.height) };
        }),
        cari: r('input[name="q_search"]'), tombolCari: r('.btn-modern-primary')
    };
})();
"""

HASIL = []
METRIK = {}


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


def waktu_respons(driver):
    try:
        return int(driver.execute_script(
            "const n = performance.getEntriesByType('navigation')[0];"
            "return n ? Math.round(n.responseEnd) : 0;"))
    except WebDriverException:
        return 0


def login(driver):
    driver.get(BASE + "/" + JALUR_LOGIN)
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: len(d.find_elements(By.NAME, "identitas")) > 0)
    driver.find_element(By.NAME, "identitas").send_keys(USER)
    driver.find_element(By.NAME, "password").send_keys(PASS)
    driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: "dashboard.php" in d.current_url
        and len(d.find_elements(By.CSS_SELECTOR, "table.table-modern")) > 0)


def pasang_viewport(driver, lebar, tinggi, ponsel):
    driver.set_window_size(lebar, tinggi)
    driver.execute_cdp_cmd("Emulation.setDeviceMetricsOverride", {
        "width": lebar, "height": tinggi,
        "deviceScaleFactor": 2 if ponsel else 1,
        "mobile": ponsel,
    })
    driver.get(BASE + "/" + JALUR_DASHBOARD)
    WebDriverWait(driver, TIMEOUT).until(
        lambda d: len(d.find_elements(By.CSS_SELECTOR, "table.table-modern tbody tr")) > 0)
    time.sleep(0.8)


def baca_layout(driver):
    return driver.execute_script(PEMANTAU_LAYOUT)


def tumpang_tindih(a, b, toleransi=1):
    if not a or not b:
        return False
    return not (a["kanan"] <= b["kiri"] + toleransi or b["kanan"] <= a["kiri"] + toleransi
                or a["atas"] + a["tinggi"] <= b["atas"] + toleransi
                or b["atas"] + b["tinggi"] <= a["atas"] + toleransi)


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


def simpan_bukti(driver, berkas):
    # Data pribadi (nama pengguna, nama pemohon, nama pemeriksa) diblur lebih dulu.
    driver.execute_script(
        "const s = document.createElement('style');"
        "s.textContent = '.nav-user-name,.user-badge{filter:blur(5px);}'"
        "  + 'table.table-modern tbody td:nth-child(2) span,'"
        "  + 'table.table-modern tbody td:nth-child(5) div{filter:blur(4px);}';"
        "document.head.appendChild(s);")
    driver.execute_script(
        "const nav = document.querySelector('.navbar-pu');"
        "const t = document.querySelector('table.table-modern');"
        "if (t) {"
        "  const tinggi = nav ? nav.getBoundingClientRect().height : 68;"
        "  t.style.scrollMarginTop = Math.round(tinggi + 14) + 'px';"
        "  t.scrollIntoView({block: 'start'});"
        "}")
    time.sleep(0.6)
    jalur = os.path.join(DIREKTORI, berkas)
    driver.save_screenshot(jalur)
    return jalur


def main():
    if not USER or USER.startswith("MASUKKAN") or not PASS or PASS.startswith("MASUKKAN"):
        print("KREDENSIAL BELUM DIISI: set variabel lingkungan ESURAT_USER dan ESURAT_PASS.")
        return 2

    mulai_total = time.time()
    driver = buat_driver()
    driver.set_page_load_timeout(60)
    print("Browser  : Edge %s (headless)" % driver.capabilities.get("browserVersion"))
    print("Mode uji : READ-ONLY | 3 viewport x 4 kriteria")
    print("-" * 78)
    login(driver)

    for indeks, (label, lebar, tinggi, ponsel, berkas) in enumerate(VIEWPORT):
        awalan = indeks * 4 + 1
        pasang_viewport(driver, lebar, tinggi, ponsel)
        data = baca_layout(driver)
        METRIK[label] = {
            "diminta": "%dx%d" % (lebar, tinggi),
            "innerWidth": data["iw"], "clientWidth": data["cw"],
            "scrollWidth": data["sw"],
            "tabel": data["tabel"], "wadahTabel": data["wadahTabel"],
            "responseEnd_ms": waktu_respons(driver),
            "bukti": berkas,
        }
        print("[%s] viewport diminta %dx%d -> innerWidth=%d | scrollWidth=%d | clientWidth=%d"
              % (label, lebar, tinggi, data["iw"], data["sw"], data["cw"]))

        def r_overflow(d=data):
            lulus = d["sw"] <= d["cw"] + 2
            return lulus, "scrollWidth=%d px vs clientWidth=%d px (selisih %d px)" % (
                d["sw"], d["cw"], d["sw"] - d["cw"])

        uji("R-%02d" % awalan, "Tidak ada overflow horizontal (%s)" % label, "Positif",
            "Lebar dokumen tidak melebihi lebar viewport", r_overflow)

        def r_navbar(d=data):
            bagian = {"merek": d["merek"], "menu": d["menu"], "pengguna": d["pengguna"]}
            hilang = [k for k, v in bagian.items() if not v or not v["tampil"] or v["tinggi"] < 10]
            keluar_view = ["%s(kanan=%d)" % (k, v["kanan"]) for k, v in bagian.items()
                           if v and (v["kiri"] < -1 or v["kanan"] > d["cw"] + 1)]
            bentrok = []
            nama = list(bagian)
            for i in range(len(nama)):
                for j in range(i + 1, len(nama)):
                    if tumpang_tindih(bagian[nama[i]], bagian[nama[j]]):
                        bentrok.append("%s~%s" % (nama[i], nama[j]))
            lulus = not hilang and not keluar_view and not bentrok and d["keluar"]["tampil"]
            return lulus, "tidak tampil=%s | keluar viewport=%s | bertumpuk=%s | tombol KELUAR=%s" % (
                hilang or "tidak ada", keluar_view or "tidak ada", bentrok or "tidak ada",
                "terlihat" if d["keluar"]["tampil"] else "tidak")

        uji("R-%02d" % (awalan + 1), "Navbar dan menu tetap terlihat serta tidak bertumpuk (%s)" % label,
            "Positif",
            "Merek, menu, dan area pengguna berada di dalam viewport dan tidak saling menutupi", r_navbar)

        def r_tabel(d=data):
            kolom = d["kolom"]
            wadah = d["wadahTabel"] or {}
            semua_terbaca = (len(kolom) == 6
                             and all(k["lebar"] > 0 and k["tinggi"] > 0 and k["teks"] for k in kolom))
            lulus = (semua_terbaca and d["tabel"] is not None and wadah.get("tampil")
                     and wadah.get("overflowX") in ("auto", "scroll")
                     and wadah.get("clientWidth", 0) <= d["cw"] + 1)
            return lulus, "%d kolom terlihat=%s | wadah %d px (overflow-x=%s) | tabel %d px" % (
                len(kolom), semua_terbaca, wadah.get("clientWidth", 0), wadah.get("overflowX", "-"),
                (d["tabel"] or {}).get("lebar", 0))

        uji("R-%02d" % (awalan + 2), "Tabel daftar surat tetap terbaca di wadah bergulir (%s)" % label,
            "Positif",
            "Enam kolom tabel terlihat dan tabel bergulir di dalam .table-responsive, bukan di halaman",
            r_tabel)

        def r_interaksi(d=data):
            hasil_klik = driver.execute_script(
                "const a = document.querySelector('.nav-link.active');"
                "if (!a) return 'menu tidak ada';"
                "const b = a.getBoundingClientRect();"
                "const e = document.elementFromPoint(Math.round(b.left + b.width / 2),"
                "                                   Math.round(b.top + b.height / 2));"
                "return (e && (e === a || a.contains(e))) ? 'menu dapat diklik' : 'tertutup elemen lain';")
            cari = d["cari"]
            tombol = d["tombolCari"]
            dalam = bool(cari and tombol
                         and cari["kiri"] >= -1 and cari["kanan"] <= d["cw"] + 1
                         and tombol["kanan"] <= d["cw"] + 1)
            lulus = hasil_klik == "menu dapat diklik" and dalam
            return lulus, "%s | form pencarian dalam viewport=%s (input kanan=%d, viewport=%d)" % (
                hasil_klik, dalam, (cari or {}).get("kanan", -1), d["cw"])

        uji("R-%02d" % (awalan + 3), "Menu dapat diklik dan form pencarian tidak meluber (%s)" % label,
            "Positif",
            "Titik tengah menu aktif menerima klik dan field pencarian berada di dalam viewport",
            r_interaksi)

        jalur = simpan_bukti(driver, berkas)
        print("        bukti   : %s (%.0f KB)" % (berkas, os.path.getsize(jalur) / 1024))
        print("-" * 78)

    driver.execute_cdp_cmd("Emulation.clearDeviceMetricsOverride", {})
    driver.quit()

    lulus = sum(1 for h in HASIL if h["status"] == "PASS")
    gagal = len(HASIL) - lulus
    total_s = round(time.time() - mulai_total, 1)
    print("RINGKASAN %s : %d kasus | %d PASS | %d FAIL | %.1f s"
          % (FITUR, len(HASIL), lulus, gagal, total_s))
    print("RINGKASAN_VIEWPORT " + json.dumps(METRIK, ensure_ascii=False))
    print("RINGKASAN_JSON " + json.dumps({
        "fitur": FITUR, "berkas": os.path.basename(__file__), "total": len(HASIL),
        "pass": lulus, "fail": gagal, "durasi_total_s": total_s,
        "bukti": [v[4] for v in VIEWPORT], "viewport": METRIK, "kasus": HASIL,
    }, ensure_ascii=False))
    return 0 if gagal == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
