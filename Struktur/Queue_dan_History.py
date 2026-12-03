# QUEUE (FIFO)
class AntreanDokumen:
    def __init__(self):
        self.daftar_antrean = []

    def masuk_antrean(self, dokumen):
        self.daftar_antrean.append(dokumen)

    def keluar_antrean(self):
        if len(self.daftar_antrean) > 0:
            return self.daftar_antrean.pop(0)  # Ambil urutan paling depan
        return None

    def lihat_terdepan(self):
        if len(self.daftar_antrean) > 0:
            return self.daftar_antrean[0]
        return None


# STACK (LIFO)
class RiwayatAktivitas:
    def __init__(self):
        self.tumpukan_log = []

    def tambah_log(self, pesan):
        self.tumpukan_log.append(pesan)

    def hapus_log_terakhir(self):
        if len(self.tumpukan_log) > 0:
            return self.tumpukan_log.pop()  # Ambil urutan paling akhir
        return None