import sys
import subprocess
import config
from bot.auto_gather import BotFarmer
from bot.multi_account import BotMultiAkun
from bot.cek_stok import BotCekStok


def jalankan_multi_gather():
    cfg = config.KONFIGURASI_INSTANCE[0]
    bot = BotMultiAkun(cfg["nama"], cfg["port"])
    bot.jalankan_putaran_multi_akun(
        jumlah_email=cfg["jumlah_email"],
        jumlah_karakter_per_email=cfg["karakter_per_email"],
        daftar_rss=cfg["daftar_rss"],
        jeda_putaran_menit=(120, 150)
    )


def jalankan_single_gather():
    cfg = config.KONFIGURASI_INSTANCE[0]
    bot = BotFarmer(cfg["nama"], cfg["port"])
    bot.jalankan_otomatis(daftar_rss=cfg["daftar_rss"])


def jalankan_cek_stok():
    cfg = config.KONFIGURASI_INSTANCE[0]
    scanner = BotCekStok(cfg["nama"], cfg["port"])
    scanner.jalankan_scan_stok(
        jumlah_email=cfg["jumlah_email"],
        jumlah_karakter_per_email=cfg["karakter_per_email"],
        file_excel=config.FILE_EXCEL_STOK,
    )


def jalankan_buat_template():
    subprocess.run([sys.executable, "tools/buat_template.py"], check=False)


MENU_FITUR = {
    "1": ("Auto Gather (Multi-Akun)", "gather", jalankan_multi_gather),
    "2": ("Auto Gather (1 Akun / Uji Coba)", "single", jalankan_single_gather),
    "3": ("Cek Stok RSS (Update Excel)", "stok", jalankan_cek_stok),
    "4": ("Buka Alat Potong Template & Koordinat", "template", jalankan_buat_template),
}


def tampilkan_menu():
    print("\n==========================================")
    print("         BOT RISE OF KINGDOMS")
    print("==========================================")
    for kode, (label, arg, _) in MENU_FITUR.items():
        print(f"  [{kode}] {label}  (shortcut: {arg})")
    print("  [0] Keluar")
    print("==========================================")


def main():
    # Mode cepat lewat argumen terminal, misal: python main.py stok
    if len(sys.argv) > 1:
        perintah = sys.argv[1].lower().strip()
        for kode, (label, arg, fungsi) in MENU_FITUR.items():
            if perintah in (kode, arg):
                print(f"[MAIN] Menjalankan: {label}")
                fungsi()
                return
        print(f"[ERROR] Perintah '{perintah}' tidak dikenali. Pilihan: gather, single, stok, template")
        return

    # Mode menu interaktif
    while True:
        tampilkan_menu()
        pilihan = input("Pilih fitur (0-4): ").strip()

        if pilihan == "0":
            print("Keluar dari bot.")
            break

        if pilihan in MENU_FITUR:
            label, _, fungsi = MENU_FITUR[pilihan]
            print(f"\n[MAIN] Memulai: {label}")
            try:
                fungsi()
            except KeyboardInterrupt:
                print("\n[MAIN] Fitur dihentikan, kembali ke menu utama.")
        else:
            print("[INFO] Pilihan tidak valid, masukkan angka sesuai menu.")


if __name__ == "__main__":
    main()