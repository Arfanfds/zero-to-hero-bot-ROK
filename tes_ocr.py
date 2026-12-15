import cv2
import numpy as np
import adbutils
import pytesseract

# Arahkan ke program Tesseract di Program Files
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
adb.connect("127.0.0.1:5555")
device = adb.device_list()[0]

pil_img = device.screenshot()
layar = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

# GANTI x, y, w, h sesuai koordinat angka yang sudah kamu catat
x, y, w, h = 684, 11, 76, 24
potongan_angka = layar[y : y + h, x : x + w]

# Preprocessing: Grayscale + perbesar 3x + Threshold hitam-putih tajam
abu = cv2.cvtColor(potongan_angka, cv2.COLOR_BGR2GRAY)
besar = cv2.resize(abu, None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)
_, hitam_putih = cv2.threshold(besar, 150, 255, cv2.THRESH_BINARY)

# Baca angka/teks dari gambar
teks = pytesseract.image_to_string(hitam_putih, config="--psm 7").strip()
print("Hasil terbaca oleh bot:", teks)