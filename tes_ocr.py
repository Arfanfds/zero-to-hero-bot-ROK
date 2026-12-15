import cv2
import numpy as np
import adbutils
import easyocr

# 1. Inisialisasi pembaca OCR (bahasa Inggris & angka)
# Saat pertama kali dijalankan, EasyOCR akan mengunduh model sekitar ~80MB (hanya sekali)
reader = easyocr.Reader(['en'], gpu=False)

# 2. Ambil screenshot terbaru dari BlueStacks
adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
adb.connect("127.0.0.1:5555")
device = adb.device_list()[0]

pil_img = device.screenshot()
layar = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

# 3. Potong area angka saja (GANTI x, y, w, h sesuai koordinat yang kamu catat!)
x, y, w, h = 684, 11, 76, 24
potongan_angka = layar[y : y + h, x : x + w]

# 4. Preprocessing: Ubah ke abu-abu & perbesar 3x agar angka kecil terbaca tajam
abu = cv2.cvtColor(potongan_angka, cv2.COLOR_BGR2GRAY)
besar = cv2.resize(abu, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)

# 5. Baca teks/angka dari gambar
hasil_baca = reader.readtext(besar, detail=0)
print("Hasil terbaca oleh bot:", hasil_baca)