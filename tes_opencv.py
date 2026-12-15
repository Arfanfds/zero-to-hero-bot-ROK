import cv2
import numpy as np
import adbutils

# 1. Hubungkan ke BlueStacks & ambil screenshot terbaru
adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
adb.connect("127.0.0.1:5555")
device = adb.device_list()[0]

screenshot_pil = device.screenshot()
# Ubah format gambar PIL (RGB) ke format OpenCV (BGR)
layar_bgr = cv2.cvtColor(np.array(screenshot_pil), cv2.COLOR_RGB2BGR)

# 2. Baca gambar template yang mau dicari
template = cv2.imread("target.png")
tinggi, lebar, _ = template.shape

# 3. Lakukan Template Matching
hasil = cv2.matchTemplate(layar_bgr, template, cv2.TM_CCOEFF_NORMED)
_, max_val, _, max_loc = cv2.minMaxLoc(hasil)

print(f"Tingkat kemiripan tertinggi: {max_val:.2f}")

# 4. Cek apakah kemiripan di atas ambang batas (80%)
threshold = 0.8
if max_val >= threshold:
    # max_loc adalah pojok kiri atas; hitung titik tengah tombol
    titik_tengah_x = max_loc[0] + (lebar // 2)
    titik_tengah_y = max_loc[1] + (tinggi // 2)

    print(f"[DITEMUKAN] Mengeklik tombol di koordinat ({titik_tengah_x}, {titik_tengah_y})!")
    device.click(titik_tengah_x, titik_tengah_y)
else:
    print("[TIDAK DITEMUKAN] Tombol tidak terlihat di layar saat ini.")