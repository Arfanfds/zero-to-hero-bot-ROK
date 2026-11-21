class BaseBot:
    def __init__(self, nama_akun, device_id):
        self.nama = nama_akun
        self.device = device_id

    def tap_layar(self, x, y):
        print(f'[{self.device}] Mengeklik koordinat ({x}, {y})')

    def ambil_screenshot(self):
        print(f'[{self.device}] Mengambil screenshot layar...')


class FarmingBot(BaseBot):
    def __init__(self, nama_akun, device_id, target_rss):
        super().__init__(nama_akun, device_id)
        self.target_rss = target_rss

    def mulai_farming(self):
        self.ambil_screenshot()
        self.tap_layar(600, 400)
        print(f'[SUKSES] {self.nama} sedang mengumpulkan {self.target_rss}')

    def jalankan_tugas(self):
        self.mulai_farming()
        print(f'[SUKSES] {self.nama} memulai farming {self.target_rss}...')


class BuilderBot(BaseBot):
    def __init__(self, nama_akun, device_id, target_bangunan):
        super().__init__(nama_akun, device_id)
        self.target_bangunan = target_bangunan

    def upgrade_bangunan(self):
        self.tap_layar(300, 700)
        print(f'[SUKSES] {self.nama} memulai upgrade {self.target_bangunan}')

    def jalankan_tugas(self):
        self.upgrade_bangunan()
        print(f'[SUKSES] {self.nama} menjalankan upgrade bangunan {self.target_bangunan}...')


semua_bot = [
    FarmingBot('Farm_01', 'emulator-001', 'food'),
    FarmingBot('Farm_02', 'emulator-002', 'wood'),
    BuilderBot('builder_01', 'emulator-003', 'city hall')
]

for i in semua_bot:
    i.jalankan_tugas()