import time
import random
from auto_gather import BotFarmer


class BotMultiAkun(BotFarmer):
    # Titik koordinat default (1280x720) — sesuaikan dengan hasil catatanmu
    KOORD_KARTU_KIRI = (338, 272)
    KOORD_KARTU_KANAN = (807, 272)
    KOORD_EMAIL_BAWAH = (637, 484)

    def tunggu_masuk_game(self, batas_waktu=45):
            print(f"[{self.nama}] Menunggu loading game selesai...")
            waktu_mulai = time.time()
            while time.time() - waktu_mulai < batas_waktu:
                # Cek apakah ikon dalam kota / luar kota sudah muncul
                if (
                    self.cari_posisi("assets/tombol_keluarkota.png")
                    or self.cari_posisi("assets/tombol_search.png")
                ):
                    print(f"[{self.nama}] Game siap!")
                    self.jeda_manusia(1.5, 2.5)
                    return True

                # Setelah 5 detik, tap layar tiap putaran biar masuk dari layar setelah loading
                if time.time() - waktu_mulai >= 5:
                    self.tap_acak(640, 580, toleransi=15)

                time.sleep(2)

            print(f"[{self.nama}] Waktu loading habis (timeout).")
            return False

    def buka_pengaturan(self):
        if not self.tunggu_dan_klik("assets/tombol_profil.png", batas_waktu=8):
            return False
        self.jeda_manusia()

        if not self.tunggu_dan_klik("assets/tombol_settings.png", batas_waktu=5):
            return False
        self.jeda_manusia()
        return True

    def ganti_karakter(self):
        print(f"\n[{self.nama}] --- Pindah ke karakter satunya ---")
        if not self.buka_pengaturan():
            return False

        if not self.tunggu_dan_klik("assets/tombol_char_mgmt.png", batas_waktu=5):
            return False
        self.jeda_manusia(1.5, 2.5)

        # Deteksi posisi ikon centang hijau
        posisi_hijau = self.cari_posisi("assets/tanda_aktif_hijau.png", threshold=0.80)
        if posisi_hijau is None:
            print(f"[{self.nama}] Gagal menemukan tanda centang hijau karakter aktif.")
            return False

        x_hijau, _ = posisi_hijau
        if x_hijau < 640:
            # Aktif di kiri -> klik kartu kanan
            print(f"[{self.nama}] Karakter aktif di KIRI. Memilih karakter KANAN...")
            self.tap_acak(*self.KOORD_KARTU_KANAN, toleransi=10)
        else:
            # Aktif di kanan -> klik kartu kiri
            print(f"[{self.nama}] Karakter aktif di KANAN. Memilih karakter KIRI...")
            self.tap_acak(*self.KOORD_KARTU_KIRI, toleransi=10)

        self.jeda_manusia()

        if not self.tunggu_dan_klik("assets/tombol_confirm.png", batas_waktu=5):
            return False

        return self.tunggu_masuk_game()

    def ganti_email(self):
        print(f"\n[{self.nama}] --- Pindah ke email berikutnya ---")
        if not self.buka_pengaturan():
            return False

        if not self.tunggu_dan_klik("assets/tombol_account.png", batas_waktu=5):
            return False
        self.jeda_manusia(1.5, 2.0)

        if not self.tunggu_dan_klik("assets/tombol_switch_accounts.png", batas_waktu=5):
            return False
        self.jeda_manusia(1.0, 1.5)

        if not self.tunggu_dan_klik("assets/tombol_dropdown_email.png", batas_waktu=5):
            return False
        self.jeda_manusia(1.0, 1.5)

        # Klik slot email paling bawah pada dropdown
        print(f"[{self.nama}] Memilih email paling bawah di dropdown...")
        self.tap_acak(*self.KOORD_EMAIL_BAWAH, toleransi=8)
        self.jeda_manusia(0.8, 1.2)

        if not self.tunggu_dan_klik("assets/tombol_login_merah.png", batas_waktu=5):
            return False

        return self.tunggu_masuk_game(batas_waktu=60)

    def kerjakan_satu_karakter(self, daftar_rss):
        # Cek & aktifkan buff
        self.cek_dan_pakai_buff()

        indeks_rss = 0
        # Pastikan keluar ke peta dulu sebelum cek slot pasukan
        if self.cari_dan_klik("assets/tombol_keluarkota.png"):
            self.jeda_manusia(1.5, 2.5)

        # Isi semua slot pasukan sampai penuh (maksimal 6 percobaan biar tidak nyangkut)
        percobaan = 0
        while self.cek_slot_kosong() and percobaan < 6:
            target_rss = daftar_rss[indeks_rss % len(daftar_rss)]
            self.kirim_satu_pasukan(target_rss, level_minimal=5)
            indeks_rss += 1
            percobaan += 1
            self.jeda_manusia(1.5, 2.5)

        print(f"[{self.nama}] Slot pasukan karakter ini sudah penuh (atau batas percobaan tercapai).")

    def jalankan_putaran_multi_akun(self, jumlah_email, jumlah_karakter_per_email, daftar_rss, jeda_putaran_menit=(5, 8)):
        putaran = 1
        while True:
            try:
                print(f"\n================ [{self.nama}] PUTARAN KE-{putaran} ================")
                for i in range(jumlah_email):
                    print(f"\n[{self.nama}] >>> Memproses Email {i + 1}/{jumlah_email}")

                    for j in range(jumlah_karakter_per_email):
                        print(f"[{self.nama}] -> Karakter {j + 1}/{jumlah_karakter_per_email}")
                        self.kerjakan_satu_karakter(daftar_rss)

                        # Kalau masih ada karakter berikutnya di email yang sama, pindah karakter
                        if j < jumlah_karakter_per_email - 1:
                            if not self.ganti_karakter():
                                print(f"[{self.nama}] Gagal ganti karakter, lanjut ke proses berikutnya.")
                                break

                    # Kalau belum di email terakhir (atau agar terus berputar), pindah ke email berikutnya
                    if not self.ganti_email():
                        print(f"[{self.nama}] Gagal ganti email, mencoba ulang setelah jeda singkat...")
                        time.sleep(10)

                istirahat_detik = random.randint(jeda_putaran_menit[0] * 60, jeda_putaran_menit[1] * 60)
                print(f"\n[{self.nama}] Semua {jumlah_email} email selesai diputar! Istirahat {istirahat_detik // 60} menit {istirahat_detik % 60} detik...")
                time.sleep(istirahat_detik)
                putaran += 1

            except KeyboardInterrupt:
                print(f"\n[{self.nama}] Bot Multi-Akun dihentikan secara manual.")
                break


# --- KONFIGURASI JENDELA EMULATOR (Mudah Ditambah Nanti) ---
KONFIGURASI_INSTANCE = [
    {
        "nama": "Jendela_1",
        "port": 5555,
        "jumlah_email": 3,
        "karakter_per_email": 2,
        "daftar_rss": [
            "assets/tombol_search_food.png",
            "assets/tombol_search_wood.png",
            "assets/tombol_search_stone.png",
            "assets/tombol_search_gold.png",
            "assets/tombol_search_gold.png"
        ],
    },
    # Nanti kalau mau tambah BlueStacks ke-2, tinggal buka komentar ini:
    # {
    #     "nama": "Jendela_2",
    #     "port": 5565,
    #     "jumlah_email": 3,
    #     "karakter_per_email": 2,
    #     "daftar_rss": ["assets/tombol_search_food.png"],
    # },
]


if __name__ == "__main__":
    # Untuk uji coba 1 jendela:
    cfg = KONFIGURASI_INSTANCE[0]
    bot = BotMultiAkun(cfg["nama"], cfg["port"])
    bot.jalankan_putaran_multi_akun(
        jumlah_email=cfg["jumlah_email"],
        jumlah_karakter_per_email=cfg["karakter_per_email"],
        daftar_rss=cfg["daftar_rss"],
        jeda_putaran_menit=(120, 120),
    )