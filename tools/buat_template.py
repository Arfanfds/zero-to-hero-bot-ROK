import cv2
import numpy as np
import adbutils

# 1. Ambil screenshot terbaru dari BlueStacks
adb = adbutils.AdbClient(host="127.0.0.1", port=5037)
adb.connect("127.0.0.1:5555")
device = adb.device_list()[0]

pil_img = device.screenshot()
gambar = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)

# 2. Munculkan jendela interaktif untuk memilih area tombol
print("Tarik kotak dengan mouse pada tombol yang diinginkan, lalu tekan ENTER atau SPASI.")
print("Tekan 'c' jika ingin membatalkan.")
x, y, lebar, tinggi = cv2.selectROI("Pilih Tombol Template", gambar, fromCenter=False, showCrosshair=True)
cv2.destroyAllWindows()

# 3. Simpan hasil potongan ke folder assets jika area dipilih
if lebar > 0 and tinggi > 0:
    potongan = gambar[y : y + tinggi, x : x + lebar]
    nama_file = input("Masukkan nama file (contoh: tombol_help): ")
    path_simpan = f"assets/{nama_file}.png"
    cv2.imwrite(path_simpan, potongan)
    print(f"[SUKSES] Tersimpan di '{path_simpan}' (Koordinat: x={x}, y={y}, w={lebar}, h={tinggi})")
else:
    print("[BATAL] Tidak ada area yang dipilih.")