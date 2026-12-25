# --- PENGATURAN UMUM & FOLDER ---
DEBUG_MODE = False  # Ubah ke False jika OCR sudah stabil dan tidak perlu simpan debug
FOLDER_DEBUG = "debug"
FILE_EXCEL_STOK = "data/stock_rss_bot.xlsx"

# --- KONFIGURASI INSTANCE & AKUN ---
# Sesuaikan isi daftar_rss, port, dan jumlah email dengan multi_account.py milikmu sebelumnya
KONFIGURASI_INSTANCE = [
    {
        "nama": "Jendela_1",
        "port": 5555,
        "jumlah_email": 10,
        "karakter_per_email": 2,
        "jeda_putaran_menit": (120, 150),
        "daftar_rss": [
            "assets/tombol_search_food.png",
            "assets/tombol_search_wood.png",
            "assets/tombol_search_stone.png",
            "assets/tombol_search_gold.png",
            "assets/tombol_search_gold.png"
        ],
    },
]

# --- KOORDINAT NAVIGASI (1280x720) ---
KOORD_PROFIL = (55, 55)
KOORD_KARTU_KIRI = (338, 272)
KOORD_KARTU_KANAN = (807, 272)
KOORD_EMAIL_BAWAH = (640, 550)

# --- PENGATURAN SCROLL DROPDOWN EMAIL (> 3 EMAIL) ---
SWIPE_EMAIL_DARI = (640, 550)   # Tengah baris email ke-3 (bawah)
SWIPE_EMAIL_KE = (640, 388)     # Tengah baris email ke-1 (atas)
JUMLAH_SWIPE_EMAIL = 2          # Naikkan ke 3-4 jika belum mentok ke email ke-10
DURASI_SWIPE_EMAIL = 0.40       # Detik (lebih kecil = lebih kencang efek scroll-nya)

# --- KOTAK OCR STOCK SCANNER (x, y, w, h) ---
# Ganti KOTAK_KD dan KOTAK_GOV_ID dengan angka hasil ukurmu yang sudah jalan di cek_stok.py
KOTAK_KD = (268, 7, 59, 24)
KOTAK_GOV_ID = (544, 148, 121, 23)

KOTAK_STAT_FOOD = (900, 246, 135, 30)
KOTAK_STAT_WOOD = (900, 318, 135, 30)
KOTAK_STAT_STONE = (900, 390, 135, 30)
KOTAK_STAT_GOLD = (900, 462, 135, 30)