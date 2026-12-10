# URL Portal SSO & Halaman Monitoring Persuratan E-Surat
SSO_URL = "https://balaipensi.my.id/"
SSO_APP_TEXT = "E-Surat"

# Ambang batas waktu respons (detik) sesuai kriteria ISO/IEC 25002 (Performance Efficiency)
MAX_RESPONSE_TIME = 2.0

# Payload uji keamanan (XSS & SQL Injection ringan)
SECURITY_PAYLOADS = [
    "<script>alert(1)</script>",
    "' OR '1'='1",
]

# Resolusi layar untuk pengujian Compatibility (lebar, tinggi)
VIEWPORT_RESOLUTIONS = [
    (1366, 768),
    (1024, 768),
]

LOCATORS = {
    "search_input": "input[placeholder*='Cari perihal' i], input[type='search'], input[type='text']",
    "btn_cari": (
        "//button[contains(translate(normalize-space(), 'CARI', 'cari'), 'cari')]"
        " | //a[contains(translate(normalize-space(), 'CARI', 'cari'), 'cari')]"
    ),
    "btn_reset": (
        "//button[contains(translate(normalize-space(), 'RESET', 'reset'), 'reset')]"
        " | //a[contains(translate(normalize-space(), 'RESET', 'reset'), 'reset')]"
    ),
    "tab_filter": (
        "//button[contains(normalize-space(), 'Semua') or contains(normalize-space(), 'Pemeriksaan Pengawas') or contains(normalize-space(), 'Proses TNDE')]"
        " | //a[contains(normalize-space(), 'Semua') or contains(normalize-space(), 'Pemeriksaan Pengawas')]"
    ),
    "btn_histori": "//button[contains(normalize-space(), 'Histori')] | //a[contains(normalize-space(), 'Histori')]",
    "table_body": "table tbody",
}