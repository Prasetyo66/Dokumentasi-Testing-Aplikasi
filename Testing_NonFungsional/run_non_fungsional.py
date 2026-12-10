import time
from selenium import webdriver
from selenium.common.exceptions import NoAlertPresentException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from test_data import (
    LOCATORS,
    MAX_RESPONSE_TIME,
    SECURITY_PAYLOADS,
    SSO_APP_TEXT,
    SSO_URL,
    VIEWPORT_RESOLUTIONS,
)


class NonFunctionalTester:
    def __init__(self, timeout: int = 15):
        self.driver = webdriver.Chrome()
        self.driver.maximize_window()
        self.wait = WebDriverWait(self.driver, timeout)

    def buka_halaman(self, url: str):
        self.driver.get(url)
        self.wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))

    def pilih_aplikasi_sso(self, app_text: str) -> bool:
        xpath = (
            f"//*[self::a or self::button or self::div or self::span]"
            f"[contains(translate(normalize-space(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{app_text.lower()}')]"
        )
        for el in self.driver.find_elements(By.XPATH, xpath):
            if el.is_displayed():
                try:
                    el.click()
                    return True
                except Exception:
                    continue
        return False

    def isi_pencarian(self, keyword: str):
        el = self.wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, LOCATORS["search_input"])))
        el.clear()
        if keyword:
            el.send_keys(keyword)
        return el

    def klik_xpath(self, xpath: str):
        btn = self.wait.until(EC.presence_of_element_located((By.XPATH, xpath)))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", btn)
        self.wait.until(EC.element_to_be_clickable((By.XPATH, xpath)))
        try:
            btn.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", btn)

    def elemen_css_tampil(self, css_selector: str) -> bool:
        return any(el.is_displayed() for el in self.driver.find_elements(By.CSS_SELECTOR, css_selector))

    def elemen_xpath_tampil(self, xpath: str) -> bool:
        return any(el.is_displayed() for el in self.driver.find_elements(By.XPATH, xpath))

    def ukur_waktu_cari(self, keyword: str) -> float:
        self.isi_pencarian(keyword)
        tbody_lama = self.driver.find_element(By.CSS_SELECTOR, LOCATORS["table_body"])

        mulai = time.perf_counter()
        self.klik_xpath(LOCATORS["btn_cari"])
        try:
            self.wait.until(EC.staleness_of(tbody_lama))
        except Exception:
            pass
        self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, LOCATORS["table_body"])))
        return time.perf_counter() - mulai

    def cek_overflow_horizontal(self, width: int, height: int) -> bool:
        self.driver.set_window_size(width, height)
        time.sleep(0.5)
        scroll_w = self.driver.execute_script("return document.documentElement.scrollWidth")
        client_w = self.driver.execute_script("return document.documentElement.clientWidth")
        return scroll_w > client_w

    def tutup(self):
        self.driver.quit()


def jalankan_pengujian_nft():
    tester = NonFunctionalTester(timeout=15)
    hasil_nft = []

    try:
        # Tahap 1: Login SSO Manual
        tester.buka_halaman(SSO_URL)
        print("Silakan login melalui Portal SSO di browser yang terbuka.")
        input("Jika sudah login & masuk ke Portal SSO / E-Surat, tekan ENTER di sini... ")

        if "monitoring" not in tester.driver.current_url.lower():
            if tester.pilih_aplikasi_sso(SSO_APP_TEXT):
                time.sleep(1.5)
                if len(tester.driver.window_handles) > 1:
                    tester.driver.switch_to.window(tester.driver.window_handles[-1])
                input("Pastikan halaman Monitoring Persuratan sudah tampil penuh, lalu tekan ENTER untuk mulai NFT... ")

        # ------------------------------------------------------------------
        # NFT-01: Performance Efficiency (Waktu respons aksi Cari/Filter < 2.0s)
        # ------------------------------------------------------------------
        try:
            durasi = tester.ukur_waktu_cari("Berita Acara")
            selisih = durasi - MAX_RESPONSE_TIME
            if durasi < MAX_RESPONSE_TIME:
                hasil_nft.append((
                    "NFT-01",
                    "Performance Efficiency",
                    "Pass",
                    f"{durasi:.2f} detik (< {MAX_RESPONSE_TIME:.1f} detik)",
                ))
            else:
                hasil_nft.append((
                    "NFT-01",
                    "Performance Efficiency",
                    "Fail",
                    f"{durasi:.2f} detik (melebihi ambang batas {selisih:.2f} detik)",
                ))
        except Exception as err:
            hasil_nft.append(("NFT-01", "Performance Efficiency", "Fail", f"Error eksekusi: {repr(err)}"))

        # Reset state setelah NFT-01 jika tombol Reset tersedia
        if tester.elemen_xpath_tampil(LOCATORS["btn_reset"]):
            tester.klik_xpath(LOCATORS["btn_reset"])
            time.sleep(0.8)

        # ------------------------------------------------------------------
        # NFT-02: Interaction Capability (Visibilitas kolom cari, tab filter, & Histori)
        # ------------------------------------------------------------------
        try:
            tester.driver.maximize_window()
            time.sleep(0.3)
            cari_ok = tester.elemen_css_tampil(LOCATORS["search_input"])
            tab_ok = tester.elemen_xpath_tampil(LOCATORS["tab_filter"])
            histori_ok = tester.elemen_xpath_tampil(LOCATORS["btn_histori"])

            if cari_ok and tab_ok and histori_ok:
                hasil_nft.append((
                    "NFT-02",
                    "Interaction Capability",
                    "Pass",
                    "Seluruh elemen utama tampil jelas dan responsif",
                ))
            else:
                hasil_nft.append((
                    "NFT-02",
                    "Interaction Capability",
                    "Fail",
                    f"Elemen tidak terlihat (cari={cari_ok}, tab_filter={tab_ok}, histori={histori_ok})",
                ))
        except Exception as err:
            hasil_nft.append(("NFT-02", "Interaction Capability", "Fail", f"Error eksekusi: {repr(err)}"))

        # ------------------------------------------------------------------
        # NFT-03: Compatibility (Tata letak pada resolusi 1366x768 & 1024x768)
        # ------------------------------------------------------------------
        try:
            hasil_resolusi = {}
            for w, h in VIEWPORT_RESOLUTIONS:
                hasil_resolusi[f"{w}x{h}"] = tester.cek_overflow_horizontal(w, h)
            tester.driver.maximize_window()

            ada_overflow = any(hasil_resolusi.values())
            if not ada_overflow:
                hasil_nft.append((
                    "NFT-03",
                    "Compatibility",
                    "Pass",
                    "Tidak terdeteksi overflow horizontal pada kedua resolusi",
                ))
            else:
                hasil_nft.append((
                    "NFT-03",
                    "Compatibility",
                    "Fail",
                    f"Terdeteksi overflow horizontal: {hasil_resolusi}",
                ))
        except Exception as err:
            hasil_nft.append(("NFT-03", "Compatibility", "Fail", f"Error eksekusi: {repr(err)}"))

        # ------------------------------------------------------------------
        # NFT-04: Security (Ketahanan input pencarian terhadap payload XSS/SQLi)
        # ------------------------------------------------------------------
        try:
            alert_terpicu = False
            for payload in SECURITY_PAYLOADS:
                tester.isi_pencarian(payload)
                tester.klik_xpath(LOCATORS["btn_cari"])
                time.sleep(0.8)
                try:
                    alert = tester.driver.switch_to.alert
                    alert.dismiss()
                    alert_terpicu = True
                    break
                except NoAlertPresentException:
                    pass

            if not alert_terpicu:
                hasil_nft.append((
                    "NFT-04",
                    "Security",
                    "Pass",
                    "Payload ditangani aman tanpa pop-up atau crash",
                ))
            else:
                hasil_nft.append((
                    "NFT-04",
                    "Security",
                    "Fail",
                    "Terdeteksi pop-up alert XSS saat input payload!",
                ))
        except Exception as err:
            hasil_nft.append(("NFT-04", "Security", "Fail", f"Error eksekusi: {repr(err)}"))

    finally:
        tester.tutup()

    print("\n=== RINGKASAN HASIL PENGUJIAN NON-FUNGSIONAL (ISO/IEC 25002) ===")
    for row in hasil_nft:
        print(f"{row[0]} | {row[1]} | Status: {row[2]} | Hasil Aktual: {row[3]}")


if __name__ == "__main__":
    jalankan_pengujian_nft()