import config
import os
from datetime import datetime
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter


class ManajerExcelStok:
    NAMA_SHEET_MAPPING = "MAPPING"
    PENANDA_RIWAYAT = "RIWAYAT UPDATE STOCK (KOTOR)"
    DEFAULT_STORAGE = (0.7, 0.7, 0.525, 0.35)  # Food, Wood, Stone, Gold (dalam M)
    DEFAULT_TAX = 0.19

    def __init__(self, path_file=config.FILE_EXCEL_STOK):
        self.path_file = path_file
        self._siapkan_gaya()

        if os.path.exists(self.path_file):
            self.wb = openpyxl.load_workbook(self.path_file)
        else:
            self.wb = openpyxl.Workbook()

        # Pastikan tab MAPPING selalu ada di posisi paling depan
        self._pastikan_sheet_mapping()

    def _siapkan_gaya(self):
        garis_tipis = Side(border_style="thin", color="000000")
        self.border = Border(
            left=garis_tipis, right=garis_tipis, top=garis_tipis, bottom=garis_tipis
        )
        self.font_bold = Font(name="Calibri", size=11, bold=True)
        self.font_biasa = Font(name="Calibri", size=11)
        self.tengah = Alignment(horizontal="center", vertical="center")
        self.kanan = Alignment(horizontal="right", vertical="center")
        self.kiri = Alignment(horizontal="left", vertical="center")

        self.fill_judul = PatternFill("solid", fgColor="00B0F0")
        self.fill_akun = PatternFill("solid", fgColor="CCFFFF")
        self.fill_kotor = PatternFill("solid", fgColor="FF7C80")
        self.fill_bersih = PatternFill("solid", fgColor="A9D08E")
        self.fill_total = PatternFill("solid", fgColor="8EA9DB")
        self.fill_storage = PatternFill("solid", fgColor="BFBFBF")

        self.fill_food = PatternFill("solid", fgColor="C6E0B4")
        self.fill_wood = PatternFill("solid", fgColor="F8CBAD")
        self.fill_stone = PatternFill("solid", fgColor="ACB9CA")
        self.fill_gold = PatternFill("solid", fgColor="FFE699")
        self.fill_riwayat = PatternFill("solid", fgColor="D9E1F2")

        self.fill_baris_bersih = PatternFill("solid", fgColor="E2EFDA")

    def _normalisasi_id(self, nilai):
        if nilai is None:
            return ""
        if isinstance(nilai, float) and nilai.is_integer():
            return str(int(nilai))
        teks = str(nilai).strip()
        if teks.endswith(".0") and teks[:-2].isdigit():
            return teks[:-2]
        return teks

    def _pastikan_sheet_mapping(self):
        if self.NAMA_SHEET_MAPPING in self.wb.sheetnames:
            return self.wb[self.NAMA_SHEET_MAPPING]

        if self.wb.sheetnames == ["Sheet"] and self.wb["Sheet"]["A1"].value is None:
            ws = self.wb["Sheet"]
            ws.title = self.NAMA_SHEET_MAPPING
        else:
            ws = self.wb.create_sheet(title=self.NAMA_SHEET_MAPPING, index=0)

        headers = ["GOVERNOR_ID", "NAMA_AKUN", "KD", "CATATAN"]
        for col, teks in enumerate(headers, start=1):
            sel = ws.cell(1, col, teks)
            sel.fill = self.fill_judul
            sel.font = self.font_bold
            sel.alignment = self.tengah
            sel.border = self.border

        ws.column_dimensions["A"].width = 20
        ws.column_dimensions["B"].width = 18
        ws.column_dimensions["C"].width = 10
        ws.column_dimensions["D"].width = 26
        ws.freeze_panes = "A2"

        self.simpan()
        return ws

    def dapatkan_nama_akun(self, gov_id, kd):
        id_bersih = self._normalisasi_id(gov_id)
        if not id_bersih or id_bersih.upper() == "UNKNOWN":
            return "ID_UNKNOWN"

        ws_map = self._pastikan_sheet_mapping()
        kd_str = "" if not kd or str(kd).upper() == "UNKNOWN" else str(kd).strip()

        for r in range(2, ws_map.max_row + 1):
            id_baris = self._normalisasi_id(ws_map.cell(r, 1).value)
            if id_baris == id_bersih:
                # Perbarui kolom KD kalau sebelumnya kosong atau karakter pindah KD
                if kd_str and self._normalisasi_id(ws_map.cell(r, 3).value) != kd_str:
                    sel_kd = ws_map.cell(r, 3, kd_str)
                    sel_kd.number_format = "@"
                    self.simpan()

                nama_manual = ws_map.cell(r, 2).value
                if nama_manual is not None and str(nama_manual).strip() != "":
                    return str(nama_manual).strip()
                return f"ID_{id_bersih}"

        # ID belum ada -> daftarkan otomatis ke baris kosong pertama di tab MAPPING
        baris_baru = 2
        while self._normalisasi_id(ws_map.cell(baris_baru, 1).value) != "":
            baris_baru += 1

        sel_id = ws_map.cell(baris_baru, 1, id_bersih)
        sel_id.font = self.font_biasa
        sel_id.alignment = self.tengah
        sel_id.border = self.border
        sel_id.number_format = "@"  # Format teks agar ID panjang tidak berubah jadi 2.03E+08

        sel_nama = ws_map.cell(baris_baru, 2, None)
        sel_nama.font = self.font_biasa
        sel_nama.alignment = self.kiri
        sel_nama.border = self.border

        sel_kd = ws_map.cell(baris_baru, 3, kd_str or None)
        sel_kd.font = self.font_biasa
        sel_kd.alignment = self.tengah
        sel_kd.border = self.border
        sel_kd.number_format = "@"

        sel_catatan = ws_map.cell(baris_baru, 4, None)
        sel_catatan.font = self.font_biasa
        sel_catatan.alignment = self.kiri
        sel_catatan.border = self.border

        self.simpan()
        print(
            f"[EXCEL] ID baru '{id_bersih}' (KD {kd_str or '-'}) ditambahkan ke tab MAPPING. "
            f"Isi kolom NAMA_AKUN di Excel jika ingin memberi alias."
        )
        return f"ID_{id_bersih}"

    def _dapatkan_atau_buat_sheet(self, kd):
        nama_sheet = str(kd)
        if nama_sheet in self.wb.sheetnames:
            return self.wb[nama_sheet]

        if self.wb.sheetnames == ["Sheet"] and self.wb["Sheet"]["A1"].value is None:
            ws = self.wb["Sheet"]
            ws.title = nama_sheet
        else:
            ws = self.wb.create_sheet(title=nama_sheet)

        self._bangun_template_sheet(ws, nama_sheet)
        return ws

    def _bangun_template_sheet(self, ws, kd):
        ws.merge_cells("A1:O1")
        ws["A1"] = f"STOCK RSS {kd}"
        ws["A1"].fill = self.fill_judul
        ws["A1"].font = self.font_bold
        ws["A1"].alignment = self.tengah
        for col in range(1, 16):
            ws.cell(1, col).border = self.border

        ws.merge_cells("A2:A3")
        ws["A2"] = "ACCOUNT"
        ws["A2"].fill = self.fill_akun

        ws.merge_cells("B2:E2")
        ws["B2"] = "KOTOR"
        ws["B2"].fill = self.fill_kotor

        ws.merge_cells("G2:J2")
        ws["G2"] = "BERSIH"
        ws["G2"].fill = self.fill_bersih

        ws.merge_cells("L2:O2")
        ws["L2"] = f"TOTAL {kd}"
        ws["L2"].fill = self.fill_total

        ws.merge_cells("Q2:T2")
        ws["Q2"] = "STORAGE"
        ws["Q2"].fill = self.fill_storage

        ws.merge_cells("U2:U3")
        ws["U2"] = "TAX"
        ws["U2"].fill = self.fill_storage

        label_rss = [
            ("FOOD", self.fill_food),
            ("WOOD", self.fill_wood),
            ("STONE", self.fill_stone),
            ("GOLD", self.fill_gold),
        ]
        for start_col in (2, 7, 12, 17):
            for offset, (teks, fill) in enumerate(label_rss):
                sel = ws.cell(3, start_col + offset, teks)
                sel.fill = fill if start_col != 17 else PatternFill("solid", fgColor="F2F2F2")
                sel.font = self.font_biasa
                sel.alignment = self.tengah

        for r in (2, 3):
            for c in list(range(1, 6)) + list(range(7, 11)) + list(range(12, 16)) + list(range(17, 22)):
                sel = ws.cell(r, c)
                sel.border = self.border
                if r == 2:
                    sel.font = self.font_biasa
                    sel.alignment = self.tengah

        for idx, col in enumerate((12, 13, 14, 15)):
            kolom_bersih = get_column_letter(7 + idx)
            sel = ws.cell(4, col, f"=SUM({kolom_bersih}4:{kolom_bersih}4)")
            sel.fill = self.fill_baris_bersih
            sel.font = self.font_bold
            sel.alignment = self.kanan
            sel.border = self.border
            sel.number_format = '0.0"M"'

        self._buat_header_riwayat(ws, baris_mulai=7)

        lebar_kolom = {
            "A": 18,
            "B": 12, "C": 12, "D": 12, "E": 12,
            "F": 3,
            "G": 12, "H": 12, "I": 12, "J": 12,
            "K": 3,
            "L": 14, "M": 14, "N": 14, "O": 14,
            "P": 6,
            "Q": 11, "R": 11, "S": 11, "T": 11,
            "U": 8,
        }
        for kol, lebar in lebar_kolom.items():
            ws.column_dimensions[kol].width = lebar

    def _buat_header_riwayat(self, ws, baris_mulai):
        ws.merge_cells(
            start_row=baris_mulai, start_column=1, end_row=baris_mulai, end_column=5
        )
        sel_judul = ws.cell(baris_mulai, 1, self.PENANDA_RIWAYAT)
        sel_judul.fill = self.fill_judul
        sel_judul.font = self.font_bold
        sel_judul.alignment = self.tengah
        for c in range(1, 6):
            ws.cell(baris_mulai, c).border = self.border

        headers = [
            ("TANGGAL & WAKTU", self.fill_riwayat),
            ("FOOD (KOTOR)", self.fill_food),
            ("WOOD (KOTOR)", self.fill_wood),
            ("STONE (KOTOR)", self.fill_stone),
            ("GOLD (KOTOR)", self.fill_gold),
        ]
        for idx, (teks, fill) in enumerate(headers, start=1):
            sel = ws.cell(baris_mulai + 1, idx, teks)
            sel.fill = fill
            sel.font = self.font_bold
            sel.alignment = self.tengah
            sel.border = self.border

    def _cari_baris_riwayat(self, ws):
        for r in range(4, ws.max_row + 1):
            if ws.cell(r, 1).value == self.PENANDA_RIWAYAT:
                return r
        baris_baru = max(7, ws.max_row + 3)
        self._buat_header_riwayat(ws, baris_baru)
        return baris_baru

    def _sisipkan_baris_aman(self, ws, indeks_baris):
        daftar_merge = []
        for rng in list(ws.merged_cells.ranges):
            if rng.min_row >= indeks_baris:
                daftar_merge.append(
                    (rng.min_row + 1, rng.min_col, rng.max_row + 1, rng.max_col)
                )
                ws.unmerge_cells(str(rng))

        ws.insert_rows(indeks_baris)

        for min_r, min_c, max_r, max_c in daftar_merge:
            ws.merge_cells(
                start_row=min_r, start_column=min_c, end_row=max_r, end_column=max_c
            )

    def _format_baris_akun(self, ws, baris, nama_akun, buat_default=False):
        sel_akun = ws.cell(baris, 1, nama_akun)
        sel_akun.font = self.font_biasa
        sel_akun.alignment = self.kiri
        sel_akun.border = self.border

        for c in range(2, 6):
            sel = ws.cell(baris, c)
            sel.font = self.font_biasa
            sel.alignment = self.kanan
            sel.border = self.border
            sel.number_format = '0.0"M"'

        for idx in range(4):
            kol_kotor = get_column_letter(2 + idx)
            kol_storage = get_column_letter(17 + idx)
            sel_bersih = ws.cell(
                baris,
                7 + idx,
                f"=MAX(0,({kol_kotor}{baris}-{kol_storage}{baris})*(1-$U{baris}))",
            )
            sel_bersih.fill = self.fill_baris_bersih
            sel_bersih.font = self.font_biasa
            sel_bersih.alignment = self.kanan
            sel_bersih.border = self.border
            sel_bersih.number_format = '0.0"M"'

        if buat_default:
            for idx, val in enumerate(self.DEFAULT_STORAGE):
                sel_st = ws.cell(baris, 17 + idx, val)
                sel_st.font = self.font_biasa
                sel_st.alignment = self.kanan
                sel_st.border = self.border
                sel_st.number_format = '0.###"M"'

            sel_tax = ws.cell(baris, 21, self.DEFAULT_TAX)
            sel_tax.font = self.font_biasa
            sel_tax.alignment = self.kanan
            sel_tax.border = self.border
            sel_tax.number_format = "0.00"

    def _perbarui_rumus_total(self, ws, baris_terakhir_akun):
        batas_bawah = max(4, baris_terakhir_akun)
        for idx, col in enumerate((12, 13, 14, 15)):
            kol_bersih = get_column_letter(7 + idx)
            sel = ws.cell(4, col, f"=SUM({kol_bersih}4:{kol_bersih}{batas_bawah})")
            sel.number_format = '0.0"M"'

    def update_stok_akun(self, kd, nama_akun, food_m, wood_m, stone_m, gold_m, gov_id=None):
        ws = self._dapatkan_atau_buat_sheet(kd)
        baris_riwayat = self._cari_baris_riwayat(ws)

        id_bersih = self._normalisasi_id(gov_id)
        label_fallback = f"ID_{id_bersih}" if id_bersih and id_bersih.upper() != "UNKNOWN" else None

        baris_target = None
        baris_fallback = None
        baris_terakhir_terisi = 3

        for r in range(4, baris_riwayat):
            val = ws.cell(r, 1).value
            if val is not None and str(val).strip() != "":
                baris_terakhir_terisi = r
                teks_akun = str(val).strip()
                if teks_akun == str(nama_akun).strip():
                    baris_target = r
                elif label_fallback and teks_akun == label_fallback:
                    baris_fallback = r

        # Auto-rename baris lama ID_xxx jika user sudah mengisi NAMA_AKUN di tab MAPPING
        if baris_target is None and baris_fallback is not None:
            baris_target = baris_fallback
            print(f"[EXCEL] Auto-rename '{label_fallback}' -> '{nama_akun}' di tab KD {kd}")

        akun_baru = False
        if baris_target is None:
            akun_baru = True
            baris_target = baris_terakhir_terisi + 1
            if baris_target > baris_riwayat - 3:
                self._sisipkan_baris_aman(ws, baris_target)
            baris_terakhir_terisi = max(baris_terakhir_terisi, baris_target)

        ws.cell(baris_target, 2, round(float(food_m), 1))
        ws.cell(baris_target, 3, round(float(wood_m), 1))
        ws.cell(baris_target, 4, round(float(stone_m), 1))
        ws.cell(baris_target, 5, round(float(gold_m), 1))

        self._format_baris_akun(ws, baris_target, nama_akun, buat_default=akun_baru)
        self._perbarui_rumus_total(ws, baris_terakhir_terisi)
        self.simpan()

    def catat_riwayat_kd(self, kd):
        ws = self._dapatkan_atau_buat_sheet(kd)
        baris_riwayat = self._cari_baris_riwayat(ws)

        tot_food = tot_wood = tot_stone = tot_gold = 0.0
        for r in range(4, baris_riwayat):
            if ws.cell(r, 1).value is not None and str(ws.cell(r, 1).value).strip() != "":
                tot_food += float(ws.cell(r, 2).value or 0.0)
                tot_wood += float(ws.cell(r, 3).value or 0.0)
                tot_stone += float(ws.cell(r, 4).value or 0.0)
                tot_gold += float(ws.cell(r, 5).value or 0.0)

        baris_log = baris_riwayat + 2
        while ws.cell(baris_log, 1).value is not None:
            baris_log += 1

        waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M")
        data_baris = [
            waktu_sekarang,
            round(tot_food, 1),
            round(tot_wood, 1),
            round(tot_stone, 1),
            round(tot_gold, 1),
        ]

        for col, nilai in enumerate(data_baris, start=1):
            sel = ws.cell(baris_log, col, nilai)
            sel.font = self.font_biasa
            sel.border = self.border
            if col == 1:
                sel.alignment = self.tengah
            else:
                sel.alignment = self.kanan
                sel.number_format = '0.0"M"'

        self.simpan()
        print(
            f"[EXCEL] Riwayat KD {kd} tersimpan ({waktu_sekarang}) -> "
            f"Food: {tot_food:.1f}M | Wood: {tot_wood:.1f}M | Stone: {tot_stone:.1f}M | Gold: {tot_gold:.1f}M"
        )

    def simpan(self):
        folder = os.path.dirname(self.path_file)
        if folder:
            os.makedirs(folder, exist_ok=True)
        self.wb.save(self.path_file)