class Pasukan:
    def __init__(self, komandan, jumlah_tentara):
        self.nama = komandan
        self.tentara = jumlah_tentara
        self.status =  'di kota'

    def kirim_gather(self, target_rss):
        if self.status != 'di kota':
            print(f'[GAGAL] {self.name} masih {self.status}, tidak bisa berangkat!')
            return
        
        self.status = 'sedang gathering'
        print(f'[SUKSES] {self.nama} berangkat membawa {self.tentara} tentara menuju tambang {target_rss}')

    def pulang_ke_kota(self):
        if self.status == 'di kota':
            print(f'[INFO] {self.name} sudah berada di kota.')
            return
        
        self.status = 'di kota'
        print(f'[SUKSES] {self.nama} telah kembali ke kota')


class AkunBot:
    def __init__(self, nama_akun, maks_antrean):
        self.nama = nama_akun
        self.maks_antrean = maks_antrean
        self.daftar_pasukan = []

    def tambah_pasukan(self, objek_pasukan):
        if len(self.daftar_pasukan) < self.maks_antrean :
            self.daftar_pasukan.append(objek_pasukan)
            print(f'[SUKSES] {objek_pasukan.nama} telah ditambahkan.')
            return
        
        print(f'[GAGAL] antrean sudah penuh')

    def kirim_semua_gather(self, target_rss):
        for pasukan in self.daftar_pasukan:
            pasukan.kirim_gather(target_rss)


akunbot1 = AkunBot('Akun1', 2)

pasukan1 = Pasukan('Belisarius', 50000)
pasukan2 = Pasukan('Joan Of Arc', 100000)
pasukan3 = Pasukan('Constance', 80000)

akunbot1.tambah_pasukan(pasukan1)
akunbot1.tambah_pasukan(pasukan2)
akunbot1.tambah_pasukan(pasukan3)

akunbot1.kirim_semua_gather('wood')