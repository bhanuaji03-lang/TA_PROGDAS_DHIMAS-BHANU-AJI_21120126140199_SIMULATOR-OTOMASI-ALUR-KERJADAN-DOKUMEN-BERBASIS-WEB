# QUEUE (FIFO)
class AntreanDokumen:
    def __init__(self):#Membuat list kosong untuk menyimpan object
        self.daftar_antrean = []

    def masuk_antrean(self, dokumen):#Enqueue menggunakan metode .append(dokumen), menambah dokumen baru kebarisan belakang
        self.daftar_antrean.append(dokumen)

    def keluar_antrean(self):#Dequeue menggunakan .pop(0) mengambil dokumen pada indeks-0 (Awal)
        if len(self.daftar_antrean) > 0:
            return self.daftar_antrean.pop(0)  # Ambil urutan paling depan
        return None

    def lihat_terdepan(self):
        if len(self.daftar_antrean) > 0:
            return self.daftar_antrean[0]#Mengemalikandokumen ke indeks-0
        return None


# STACK (LIFO)
class RiwayatAktivitas:
    def __init__(self):
        self.tumpukan_log = []#Menampung catatan aktivitas sistem

    def tambah_log(self, pesan):#Menumpuk catatan baru ke paling atas
        self.tumpukan_log.append(pesan)

    def hapus_log_terakhir(self):#Menghapus elemen terakhir yang masuk dalam list
        if len(self.tumpukan_log) > 0:
            return self.tumpukan_log.pop()  # Ambil urutan paling akhir
        return None