import os
import time
import random
import re
from bot.bot_dasar import BotRoK


class BotFarmer(BotRoK):
    def jeda_manusia(self, min_detik=0.8, max_detik=1.5):
        time.sleep(random.uniform(min_detik, max_detik))

    def cek_slot_kosong(self):
        # GANTI x, y, w, h sesuai koordinat tulisan antrean pasukan (misal: 2/4) di kanan layar
        teks = self.baca_teks(1208, 138, 43, 17)
        print(f"[{self.nama}] Pembacaan slot pasukan: '{teks}'")

        # Cari pola "angka/angka" seperti 2/4 atau 3/5 menggunakan Regex
        cocok = re.search(r"(\d+)\s*/\s*(\d+)", teks)
        if cocok:
            aktif = int(cocok.group(1))
            maksimal = int(cocok.group(2))
            print(f"[{self.nama}] Status pasukan: {aktif} dari {maksimal} slot terpakai.")
            return aktif < maksimal

        # Jika indikator slot tidak muncul di layar (0 pasukan keluar), berarti semua slot kosong
        return True

    def baca_level_rss(self, pos_plus, simpan_debug=None):
        px, py = pos_plus
        # Perkiraan posisi teks "Level: X" di atas tombol '+' untuk layar 1280x720
        x = max(0, px - 95)
        y = max(0, py - 48)
        teks = self.baca_teks(x, y, 100, 30, threshold_biner=165, simpan_debug=simpan_debug)

        angka = re.findall(r"\d+", teks)
        if angka:
            level = int(angka[-1])  # Ambil angka terakhir biar aman kalau "Level" kebaca "Leve1"
            if 1 <= level <= 12:
                return level
        return None

    def reset_ke_level_maks(self, pos_plus, maks_klik=6):
        level_sekarang = self.baca_level_rss(pos_plus, simpan_debug="debug_level.png")
        for _ in range(maks_klik):
            self.tap_acak(*pos_plus, toleransi=3)
            time.sleep(0.35)
            level_baru = self.baca_level_rss(pos_plus)

            if level_sekarang is not None and level_baru is not None:
                if level_baru == level_sekarang:
                    print(f"[{self.nama}] Level udah mentok di maks: Level {level_baru}")
                    return level_baru
                if level_baru > level_sekarang:
                    level_sekarang = level_baru
            elif level_baru is not None:
                level_sekarang = level_baru

        if level_sekarang is not None:
            print(f"[{self.nama}] Level setelah reset: Level {level_sekarang}")
        else:
            print(f"[{self.nama}] Angka level gagal kebaca OCR (cek debug_level.png), pakai batas klik cadangan.")
        return level_sekarang

    def tutup_panel_search(self):
        # Klik tombol '<' di pojok kiri atas biar menu Search nutup tanpa kepencet tambang/barbarian
        if self.cari_posisi("assets/tombol_minus_rss.png", threshold=0.75):
            self.tap_acak(42, 45, toleransi=5)
            self.jeda_manusia(0.6, 1.0)

    def kirim_satu_pasukan(self, gambar_jenis_rss="assets/tombol_search_food.png", level_minimal=5):
        print(f"\n[{self.nama}] --- Memulai siklus pengiriman pasukan ({gambar_jenis_rss}) ---")

        if self.cari_dan_klik("assets/tombol_keluarkota.png"):
            self.jeda_manusia(1.5, 2.5)

        if not self.tunggu_dan_klik("assets/tombol_search.png"):
            return False
        self.jeda_manusia()

        if not self.tunggu_dan_klik(gambar_jenis_rss):
            return False
        self.jeda_manusia()

        # Simpan koordinat tombol sebelum klik Search pertama kali
        pos_minus = self.cari_posisi("assets/tombol_minus_rss.png", threshold=0.80)
        pos_plus = self.cari_posisi("assets/tombol_plus_rss.png", threshold=0.80)
        pos_cari = self.cari_posisi("assets/tombol_cari_rss.png", threshold=0.80)

        if not (pos_minus and pos_plus and pos_cari):
            print(f"[{self.nama}] Tombol -, +, atau Search nggak ketemu di panel RSS.")
            self.tutup_panel_search()
            return False

        # Naikkan lagi level ke paling tinggi buat karakter ini
        level_saat_ini = self.reset_ke_level_maks(pos_plus)
        percobaan_turun = 0
        batas_turun_fallback = 3  # Cuma kepakai kalau OCR gagal baca angka
        ditemukan = False

        while True:
            if level_saat_ini is not None:
                print(f"[{self.nama}] Nyari RSS Level {level_saat_ini}...")
            else:
                print(f"[{self.nama}] Nyari RSS (turun ke-{percobaan_turun})...")

            self.tap_acak(*pos_cari, toleransi=8)
            self.jeda_manusia(1.2, 1.8)

            if self.tunggu_dan_klik("assets/tombol_gather.png", batas_waktu=3):
                ditemukan = True
                break

            # Pastikan panel masih kebuka (tombol '-' masih ada)
            if not self.cari_posisi("assets/tombol_minus_rss.png", threshold=0.75):
                print(f"[{self.nama}] Panel pencarian udah nutup tapi tombol Gather nggak muncul.")
                return False

            if level_saat_ini is not None:
                if level_saat_ini <= level_minimal:
                    print(f"[{self.nama}] RSS kosong sampai batas minimal (Level {level_minimal}). Lanjut RSS berikutnya.")
                    self.tutup_panel_search()
                    return False
                level_saat_ini -= 1
            else:
                if percobaan_turun >= batas_turun_fallback:
                    print(f"[{self.nama}] Batas turun cadangan habis. Lanjut RSS berikutnya.")
                    self.tutup_panel_search()
                    return False
                percobaan_turun += 1

            print(f"[{self.nama}] Nggak ketemu, nurunin 1 level...")
            self.tap_acak(*pos_minus, toleransi=3)
            self.jeda_manusia(0.5, 0.9)

        if not ditemukan:
            return False

        self.jeda_manusia()

        if not self.tunggu_dan_klik("assets/tombol_new_troops.png"):
            print(f"[{self.nama}] Slot antrean pasukan penuh atau nggak tersedia.")
            return False
        self.jeda_manusia()

        if self.tunggu_dan_klik("assets/tombol_minus_komandan.png", batas_waktu=2, threshold=0.80):
            print(f"[{self.nama}] Komandan sekunder dilepas.")
            self.jeda_manusia(0.5, 0.9)

        if not self.tunggu_dan_klik("assets/tombol_march.png"):
            return False

        print(f"[{self.nama}] [SUKSES] Pasukan berhasil berangkat!")
        return True

    def buff_sedang_aktif(self):
        daftar_ikon_aktif = [
            "assets/ikon_buff_aktif_24h.png",
            "assets/ikon_buff_aktif_8h.png",
        ]
        for ikon in daftar_ikon_aktif:
            if os.path.exists(ikon) and self.cari_posisi(ikon, threshold=0.80):
                return True
        return False

    def cek_dan_pakai_buff(self):
        # 1. Cek visual apakah buff gathering (24h atau 8h) sudah aktif
        if self.buff_sedang_aktif():
            print(f"[{self.nama}] Buff gathering sudah aktif. Lanjut farming.")
            return True

        print(f"[{self.nama}] Buff gathering tidak aktif. Mengecek tas...")

        # 2. Cek apakah ikon tas langsung terlihat; kalau bar terlipat, buka dulu
        if not self.cari_dan_klik("assets/tombol_tas.png", threshold=0.80):
            if self.tunggu_dan_klik("assets/tombol_buka_menu.png", batas_waktu=3, threshold=0.80):
                self.jeda_manusia(0.8, 1.2)
            if not self.tunggu_dan_klik("assets/tombol_tas.png", batas_waktu=4, threshold=0.80):
                print(f"[{self.nama}] Gagal membuka tas. Skip buff.")
                return False

        self.jeda_manusia(0.8, 1.2)
        berhasil_pakai = False

        try:
            # 3. Pindah ke tab Boosts
            if not self.tunggu_dan_klik("assets/tab_boosts.png", batas_waktu=4, threshold=0.80):
                print(f"[{self.nama}] Tab Boosts tidak ketemu. Skip buff.")
                return False
            self.jeda_manusia(0.8, 1.2)

            # 4. Prioritas 24 jam dulu, baru 8 jam
            buff_terpilih = None
            if os.path.exists("assets/item_buff_24h.png") and self.cari_dan_klik("assets/item_buff_24h.png", threshold=0.80):
                buff_terpilih = "24 jam"
            elif os.path.exists("assets/item_buff_8h.png") and self.cari_dan_klik("assets/item_buff_8h.png", threshold=0.80):
                buff_terpilih = "8 jam"

            if not buff_terpilih:
                print(f"[{self.nama}] Stok buff 24 jam & 8 jam kosong. Skip buff.")
                return False

            self.jeda_manusia(0.6, 1.0)

            # 5. Klik Use (langsung aktif)
            if self.tunggu_dan_klik("assets/tombol_use_buff.png", batas_waktu=3, threshold=0.80):
                print(f"[{self.nama}] [SUKSES] Buff gathering {buff_terpilih} berhasil diaktifkan!")
                berhasil_pakai = True
                self.jeda_manusia(0.8, 1.2)
            else:
                print(f"[{self.nama}] Tombol Use tidak ditemukan.")

        finally:
            # 6. Selalu tutup tas biar bot tidak nyangkut di dalam menu
            self.tunggu_dan_klik("assets/tombol_tutup_tas.png", batas_waktu=4, threshold=0.80)
            self.jeda_manusia(0.8, 1.2)

        return berhasil_pakai

    def jalankan_otomatis(self, daftar_rss):
        indeks_rss = 0
        print(f"[{self.nama}] Mode Auto-Gathering Otonom AKTIF! (Tekan Ctrl+C di terminal untuk berhenti)")

        while True:
            try:
                # Pastikan berada di tampilan peta sebelum mengecek slot
                if self.cari_dan_klik("assets/tombol_keluarkota.png"):
                    self.jeda_manusia(1.5, 2.5)

                if self.cek_slot_kosong():
                    target_rss = daftar_rss[indeks_rss % len(daftar_rss)]
                    self.kirim_satu_pasukan(target_rss, level_minimal=5)
                    indeks_rss += 1
                    self.jeda_manusia(2.0, 3.5)
                else:
                    waktu_tunggu = random.randint(45, 75)
                    print(f"[{self.nama}] Semua slot penuh. Istirahat {waktu_tunggu} detik...")
                    time.sleep(waktu_tunggu)

            except KeyboardInterrupt:
                print(f"\n[{self.nama}] Bot dihentikan secara manual oleh pengguna.")
                break

    


if __name__ == "__main__":
    farmer = BotFarmer("Akun_Utama", 5555)

    # Masukkan daftar aset RSS yang ingin dirotasi (bisa tambah kayu/batu/emas kalau asetnya sudah dipotong)
    target_farming = [
        "assets/tombol_search_food.png",
        "assets/tombol_search_wood.png",
        "assets/tombol_search_stone.png",
        "assets/tombol_search_gold.png",
        "assets/tombol_search_gold.png"
    ]
    farmer.jalankan_otomatis(target_farming)