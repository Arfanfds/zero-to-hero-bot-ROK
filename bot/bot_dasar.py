import os
import config
import time
import random
import cv2
import numpy as np
import adbutils
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


class BotRoK:
    def __init__(self, nama_akun, port_emulator):
        self.nama = nama_akun
        self.alamat = f"127.0.0.1:{port_emulator}"

        adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
        adb.connect(self.alamat)
        self.device = adb.device(serial=self.alamat)
        print(f"[{self.nama}] Berhasil terhubung ke {self.alamat}")

    def ambil_layar(self):
        pil_img = self.device.screenshot()
        return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

    def tap_acak(self, x, y, toleransi=5):
        x_final = x + random.randint(-toleransi, toleransi)
        y_final = y + random.randint(-toleransi, toleransi)
        self.device.click(x_final, y_final)
        print(f"[{self.nama}] Klik di ({x_final}, {y_final})")

    def swipe_acak(self, x1, y1, x2, y2, durasi=0.40, toleransi=8):
            x1_final = x1 + random.randint(-toleransi, toleransi)
            y1_final = y1 + random.randint(-toleransi, toleransi)
            x2_final = x2 + random.randint(-toleransi, toleransi)
            y2_final = y2 + random.randint(-toleransi, toleransi)
            durasi_final = round(random.uniform(durasi * 0.9, durasi * 1.1), 2)
            self.device.swipe(x1_final, y1_final, x2_final, y2_final, duration=durasi_final)
            print(
                f"[{self.nama}] Swipe dari ({x1_final}, {y1_final}) "
                f"ke ({x2_final}, {y2_final}) ({durasi_final}s)"
            )

    def cari_dan_klik(self, path_template, threshold=0.85):
        layar = self.ambil_layar()
        template = cv2.imread(path_template)
        if template is None:
            print(f"[ERROR] File gambar tidak ditemukan: '{path_template}'")
            return False
        tinggi, lebar, _ = template.shape

        hasil = cv2.matchTemplate(layar, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(hasil)

        if max_val >= threshold:
            tengah_x = max_loc[0] + (lebar // 2)
            tengah_y = max_loc[1] + (tinggi // 2)
            print(f"[{self.nama}] Menemukan '{path_template}' (skor: {max_val:.2f})")
            self.tap_acak(tengah_x, tengah_y)
            return True

        return False

    def baca_teks(
            self,
            x,
            y,
            w,
            h,
            threshold_biner=150,
            simpan_debug=None,
            invert=False,
            whitelist=None,
            pakai_otsu=False,
        ):
            layar = self.ambil_layar()
            potongan = layar[y : y + h, x : x + w]

            abu = cv2.cvtColor(potongan, cv2.COLOR_BGR2GRAY)
            besar = cv2.resize(abu, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)

            tipe_thresh = cv2.THRESH_BINARY_INV if invert else cv2.THRESH_BINARY
            if pakai_otsu:
                tipe_thresh |= cv2.THRESH_OTSU
                _, hitam_putih = cv2.threshold(besar, 0, 255, tipe_thresh)
            else:
                _, hitam_putih = cv2.threshold(besar, threshold_biner, 255, tipe_thresh)

            if simpan_debug and config.DEBUG_MODE:
                os.makedirs(config.FOLDER_DEBUG, exist_ok=True)
                path_debug = os.path.join(config.FOLDER_DEBUG, os.path.basename(simpan_debug))
                cv2.imwrite(path_debug, hitam_putih)

            konfig = "--psm 7"
            if whitelist:
                konfig += f" -c tessedit_char_whitelist={whitelist}"

            return pytesseract.image_to_string(hitam_putih, config=konfig).strip()

    def tunggu_dan_klik(self, path_template, batas_waktu=5, threshold=0.85):
        waktu_mulai = time.time()
        while time.time() - waktu_mulai < batas_waktu:
            if self.cari_dan_klik(path_template, threshold):
                return True
            time.sleep(0.5)
        print(f"[{self.nama}] Gagal menemukan '{path_template}' setelah {batas_waktu} detik.")
        return False

    def cari_posisi(self, path_template, threshold=0.85):
        layar = self.ambil_layar()
        template = cv2.imread(path_template)
        if template is None:
            print(f"[ERROR] File gambar tidak ditemukan: '{path_template}'")
            return None

        tinggi, lebar, _ = template.shape
        hasil = cv2.matchTemplate(layar, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(hasil)

        if max_val >= threshold:
            tengah_x = max_loc[0] + (lebar // 2)
            tengah_y = max_loc[1] + (tinggi // 2)
            return (tengah_x, tengah_y)
        return None

# --- UJI COBA KEMAMPUAN LENGKAP BOT ---
if __name__ == "__main__":
    bot = BotRoK("Akun_Utama", 5555)
    rss_terbaca = bot.baca_teks(684, 11, 76, 24)
    print(f"Jumlah RSS saat ini: {rss_terbaca}")
