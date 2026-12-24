import re
from multi_account import BotMultiAkun, KONFIGURASI_INSTANCE
from excel_stok import ManajerExcelStok


class BotCekStok(BotMultiAkun):
    # Ganti semua kotak (x, y, w, h) ini dengan hasil pengukuran buat_template.py
    KOTAK_KD = (268, 7, 59, 24)
    KOTAK_GOV_ID = (544, 148, 121, 23)

    KOTAK_STAT_FOOD = (900, 246, 135, 30)
    KOTAK_STAT_WOOD = (900, 318, 135, 30)
    KOTAK_STAT_STONE = (900, 390, 135, 30)
    KOTAK_STAT_GOLD = (900, 462, 135, 30)

    # Koordinat cadangan tombol profil pojok kiri atas (1280x720)
    KOORD_PROFIL = (55, 55)

    def konversi_ke_m(self, teks):
        """Ubah teks seperti '349.3M', '1.2B', '1B', '520K' menjadi float satuan M."""
        if not teks:
            return 0.0

        bersih = teks.upper().replace(" ", "")
        # Jika ada akhiran K/M/B, anggap koma sebagai titik desimal kalau OCR meleset
        cocok = re.search(r"(\d+(?:[.,]\d+)?)\s*([KMB])", bersih)
        if cocok:
            angka = float(cocok.group(1).replace(",", "."))
            satuan = cocok.group(2)
            if satuan == "B":
                return round(angka * 1000.0, 1)
            if satuan == "M":
                return round(angka, 1)
            if satuan == "K":
                return round(angka / 1000.0, 1)

        # Jika tidak ada akhiran (jumlah di bawah 1K / angka mentah)
        angka_polos = re.findall(r"\d+", bersih.replace(",", ""))
        if angka_polos:
            return round(float(angka_polos[0]) / 1_000_000.0, 1)

        return 0.0

    def baca_nomor_kd(self):
        # Pastikan berada di peta luar kota agar nomor KD tampil (bukan nama zaman)
        if self.cari_dan_klik("assets/tombol_keluarkota.png", threshold=0.80):
            self.jeda_manusia(1.5, 2.5)

        teks = self.baca_teks(
            *self.KOTAK_KD,
            invert=True,
            pakai_otsu=True,
            whitelist="#0123456789",
            simpan_debug="debug_kd.png",
        )
        cocok = re.search(r"(\d{4})", teks)
        if cocok:
            return cocok.group(1)

        angka = re.findall(r"\d+", teks)
        return angka[0] if angka else "UNKNOWN"

    def baca_rss_statistics(self):
        hasil = {"food": 0.0, "wood": 0.0, "stone": 0.0, "gold": 0.0}

        # Buka Tas (buka bar menu bawah dulu jika terlipat)
        if not self.cari_dan_klik("assets/tombol_tas.png", threshold=0.80):
            if self.tunggu_dan_klik("assets/tombol_buka_menu.png", batas_waktu=3, threshold=0.80):
                self.jeda_manusia(0.8, 1.2)
            if not self.tunggu_dan_klik("assets/tombol_tas.png", batas_waktu=4, threshold=0.80):
                print(f"[{self.nama}] Gagal membuka Tas untuk cek stok.")
                return hasil

        self.jeda_manusia(0.8, 1.2)
        stat_terbuka = False

        try:
            if not self.tunggu_dan_klik("assets/tombol_statistics.png", batas_waktu=4, threshold=0.80):
                print(f"[{self.nama}] Tombol Statistics tidak ketemu.")
                return hasil

            stat_terbuka = True
            self.jeda_manusia(1.0, 1.5)

            kotak_map = {
                "food": self.KOTAK_STAT_FOOD,
                "wood": self.KOTAK_STAT_WOOD,
                "stone": self.KOTAK_STAT_STONE,
                "gold": self.KOTAK_STAT_GOLD,
            }

            for jenis, kotak in kotak_map.items():
                teks = self.baca_teks(
                    *kotak,
                    invert=True,
                    pakai_otsu=True,
                    whitelist="0123456789.,KMBkmb",
                    simpan_debug=f"debug_stat_{jenis}.png",
                )
                hasil[jenis] = self.konversi_ke_m(teks)
                print(f"[{self.nama}] OCR {jenis.upper()}: '{teks}' -> {hasil[jenis]}M")

        finally:
            if stat_terbuka:
                self.tunggu_dan_klik("assets/tombol_tutup_stat.png", batas_waktu=4, threshold=0.80)
                self.jeda_manusia(0.6, 1.0)
            self.tunggu_dan_klik("assets/tombol_tutup_tas.png", batas_waktu=4, threshold=0.80)
            self.jeda_manusia(0.8, 1.2)

        return hasil

    def baca_governor_id(self):
        # Buka Governor Profile (coba template, jika gagal pakai koordinat tetap)
        if not self.tunggu_dan_klik("assets/tombol_profil.png", batas_waktu=3, threshold=0.75):
            self.tap_acak(*self.KOORD_PROFIL, toleransi=6)
        self.jeda_manusia(1.0, 1.5)

        gov_id = "UNKNOWN"
        try:
            teks = self.baca_teks(
                *self.KOTAK_GOV_ID,
                invert=True,
                pakai_otsu=True,
                whitelist="ID:()0123456789",
                simpan_debug="debug_gov_id.png",
            )
            cocok = re.search(r":\s*(\d{6,})", teks)
            if cocok:
                gov_id = cocok.group(1)
            else:
                angka = re.findall(r"\d{6,}", teks)
                if angka:
                    gov_id = angka[-1]
            print(f"[{self.nama}] OCR Governor ID: '{teks}' -> {gov_id}")
        finally:
            self.tunggu_dan_klik("assets/tombol_tutup_profil.png", batas_waktu=4, threshold=0.80)
            self.jeda_manusia(0.8, 1.2)

        return gov_id

    def scan_satu_karakter(self, manajer_excel):
        kd = self.baca_nomor_kd()
        rss = self.baca_rss_statistics()
        gov_id = self.baca_governor_id()

        nama_akun = manajer_excel.dapatkan_nama_akun(gov_id, kd)
        print(
            f"[{self.nama}] >>> KD {kd} | {nama_akun} | "
            f"F:{rss['food']}M W:{rss['wood']}M S:{rss['stone']}M G:{rss['gold']}M"
        )

        manajer_excel.update_stok_akun(
            kd=kd,
            nama_akun=nama_akun,
            food_m=rss["food"],
            wood_m=rss["wood"],
            stone_m=rss["stone"],
            gold_m=rss["gold"],
            gov_id=gov_id,
        )
        return kd
    
    def jalankan_scan_stok(self, jumlah_email, jumlah_karakter_per_email, file_excel="stock_rss_bot.xlsx"):
        manajer = ManajerExcelStok(file_excel)
        kd_terupdate = set()

        print(f"\n================ [{self.nama}] MULAI SCAN STOK RSS ================")
        try:
            for i in range(jumlah_email):
                print(f"\n[{self.nama}] >>> Scan Email {i + 1}/{jumlah_email}")
                for j in range(jumlah_karakter_per_email):
                    print(f"[{self.nama}] -> Scan Karakter {j + 1}/{jumlah_karakter_per_email}")
                    kd = self.scan_satu_karakter(manajer)
                    if kd and kd != "UNKNOWN":
                        kd_terupdate.add(kd)

                    if j < jumlah_karakter_per_email - 1:
                        if not self.ganti_karakter():
                            print(f"[{self.nama}] Gagal ganti karakter, lanjut ke email berikutnya.")
                            break

                # Jika masih ada email berikutnya, pindah email
                if i < jumlah_email - 1:
                    if not self.ganti_email():
                        print(f"[{self.nama}] Gagal ganti email, menghentikan scan.")
                        break
        except KeyboardInterrupt:
            print(f"\n[{self.nama}] Scan dihentikan manual.")
        finally:
            # Catat 1 baris riwayat total kotor untuk setiap KD yang baru saja dipindai
            for kd in sorted(kd_terupdate):
                manajer.catat_riwayat_kd(kd)
            print(f"\n[{self.nama}] Scan selesai! Hasil tersimpan di '{file_excel}'.")


if __name__ == "__main__":
    cfg = KONFIGURASI_INSTANCE[0]
    scanner = BotCekStok(cfg["nama"], cfg["port"])
    scanner.jalankan_scan_stok(
        jumlah_email=cfg["jumlah_email"],
        jumlah_karakter_per_email=cfg["karakter_per_email"],
        file_excel="stock_rss_bot.xlsx",
    )