import time
import random
import re
from bot_dasar import BotRoK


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

    def kirim_satu_pasukan(self, gambar_jenis_rss="assets/tombol_search_food.png"):
        print(f"\n[{self.nama}] --- Memulai siklus pengiriman pasukan ({gambar_jenis_rss}) ---")

        if self.cari_dan_klik("assets/tombol_keluarkota.png"):
            self.jeda_manusia(1.5, 2.5)

        if not self.tunggu_dan_klik("assets/tombol_search.png"):
            return False
        self.jeda_manusia()

        if not self.tunggu_dan_klik(gambar_jenis_rss):
            return False
        self.jeda_manusia()

        if not self.tunggu_dan_klik("assets/tombol_cari_rss.png"):
            return False
        self.jeda_manusia(1.2, 2.0)

        if not self.tunggu_dan_klik("assets/tombol_gather.png"):
            print(f"[{self.nama}] Tambang sudah ditempati orang lain atau gagal diklik.")
            return False
        self.jeda_manusia()

        if not self.tunggu_dan_klik("assets/tombol_new_troops.png"):
            print(f"[{self.nama}] Slot antrean pasukan penuh atau tidak tersedia.")
            return False
        self.jeda_manusia()

        if not self.tunggu_dan_klik("assets/tombol_march.png"):
            return False

        print(f"[{self.nama}] [SUKSES] Pasukan berhasil diberangkatkan ke tambang!")
        return True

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
                    berhasil = self.kirim_satu_pasukan(target_rss)
                    if berhasil:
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