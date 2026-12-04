from datetime import datetime, date
#Pada bagian ini, memuat konsep OOP(Object Oriented Programming) atau blueprint berbagai jenis dokumen administrasi

# Class Induk (Memuat atribut yang pasti dimiliki oleh semuajenis surat yaitu)
#id_dokumen, judul, pemohon, __status, penyetuju, waktu_pengajuan, waktu_proses
#Enkapsulasi terdapat pada self.__status = "Menunggu"(Tanda "__" yang dimana dokumen bersifat private)
#Inheritance yang diberikan ID, pemohon, status, dan waktu pengajuan surat
#Polymorphism setiap Child class overriding metode info_ringkas() & detail_lengkap() milik Class Dokumen
#Untuk menghasilkan class yang sesuai
class Dokumen:
    def __init__(self, id_dokumen, judul, pemohon):
        self.id_dokumen = id_dokumen
        self.judul = judul
        self.pemohon = pemohon
        self.__status = "Menunggu"  # Private
        self.penyetuju = "-"
        self.waktu_pengajuan = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        self.waktu_proses = "-"

    def lihat_status(self):
        return self.__status

    def ubah_status(self, status_baru, nama_penyetuju):
        self.__status = status_baru
        self.penyetuju = nama_penyetuju
        self.waktu_proses = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

    def info_ringkas(self):
        return "-"

    def detail_lengkap(self):
        return "Tidak ada detail tambahan."


# Class Turunan 1 (Memuat Dokumen pengajuan dana yang mewarisi dokumen melalui super()__init__)
#dalam class ini menambahkan atribut spesifik yakni (self.jumlah_uang)
class PengajuanDana(Dokumen):
    def __init__(self, id_dokumen, judul, pemohon, jumlah_uang):
        super().__init__(id_dokumen, judul, pemohon)
        self.jumlah_uang = jumlah_uang

    def info_ringkas(self):
        return f"Dana Rp {self.jumlah_uang:,}"

    def detail_lengkap(self):
        return f"Nominal Pengajuan: Rp {self.jumlah_uang:,}"


# Class Turunan 2 (Dalam Child class ini menambahkan atribut tanggal_mulai, tanggal_selesai, lama_cuti, 
# penjelasan, cuti_ke. Dengan pembatasan cuti maksimal 10hari)
class SuratCuti(Dokumen):
    def __init__(self, id_dokumen, judul, pemohon, tanggal_mulai, tanggal_selesai, penjelasan, cuti_ke):
        super().__init__(id_dokumen, judul, pemohon)
        self.tanggal_mulai = tanggal_mulai
        self.tanggal_selesai = tanggal_selesai
        self.lama_cuti = (tanggal_selesai - tanggal_mulai).days + 1
        self.penjelasan = penjelasan
        self.cuti_ke = cuti_ke

    def info_ringkas(self):
        tgl1 = self.tanggal_mulai.strftime("%d/%m/%Y")
        tgl2 = self.tanggal_selesai.strftime("%d/%m/%Y")
        return f"Cuti {self.lama_cuti} hari ({tgl1} - {tgl2}) | Ke-{self.cuti_ke}/3"

    def detail_lengkap(self):
        return (
            f"Rentang: {self.tanggal_mulai.strftime('%d-%m-%Y')} s/d {self.tanggal_selesai.strftime('%d-%m-%Y')} ({self.lama_cuti} hari)\n"
            f"Kuota Terpakai: {self.cuti_ke} dari maksimal 10 kali\n"
            f"Penjelasan Singkat: {self.penjelasan}"
        )


# Class Turunan 3 (Dalam child class ini menambahkan kategori_izin(Memuat Hal Urgent & Izin lainnya), 
# keterangan, dan lama_izin)
class SuratIzin(Dokumen):
    def __init__(self, id_dokumen, judul, pemohon, kategori_izin, keterangan, tanggal_mulai, tanggal_selesai):
        super().__init__(id_dokumen, judul, pemohon)
        self.kategori_izin = kategori_izin
        self.keterangan = keterangan
        self.tanggal_mulai = tanggal_mulai
        self.tanggal_selesai = tanggal_selesai
        self.lama_izin = (tanggal_selesai - tanggal_mulai).days + 1

    def info_ringkas(self):
        tgl1 = self.tanggal_mulai.strftime("%d/%m/%Y")
        tgl2 = self.tanggal_selesai.strftime("%d/%m/%Y")
        return f"{self.kategori_izin} - {self.lama_izin} hari ({tgl1} - {tgl2})"

    def detail_lengkap(self):
        return (
            f"Kategori: {self.kategori_izin}\n"
            f"Rentang: {self.tanggal_mulai.strftime('%d-%m-%Y')} s/d {self.tanggal_selesai.strftime('%d-%m-%Y')} ({self.lama_izin} hari)\n"
            f"Keterangan: {self.keterangan}"
        )


# Class Turunan 4 (Dalam Child Class ini tidak terdapat tanggal selesai)
class SuratSakit(Dokumen):
    def __init__(self, id_dokumen, judul, pemohon, tanggal_mulai, keterangan_awal="-"):
        super().__init__(id_dokumen, judul, pemohon)
        self.tanggal_mulai = tanggal_mulai
        self.keterangan_awal = keterangan_awal
        self.tanggal_masuk = None          # Diisi saat karyawan sudah masuk kantor lagi
        self.surat_dokter = "Belum ada"    # Diisi saat verifikasi ulang/ > 3 Hari

    def hitung_durasi_sakit(self):
        # Jika sudah masuk kantor, hitung sampai tanggal masuk. jika belum, hitung sampai hari ini
        tanggal_akhir = self.tanggal_masuk if self.tanggal_masuk is not None else date.today()
        selisih = (tanggal_akhir - self.tanggal_mulai).days + 1
        return max(1, selisih)

    def perlu_verifikasi_ulang(self):
        # Wajib verifikasi surat dokter jika > 3 hari dan belum verifikasi
        return self.hitung_durasi_sakit() > 3 and self.surat_dokter == "Belum ada"

    def lapor_masuk_kantor(self, tanggal_kembali):
        self.tanggal_masuk = tanggal_kembali

    def info_ringkas(self):
        tgl_mulai = self.tanggal_mulai.strftime("%d/%m/%Y")
        durasi = self.hitung_durasi_sakit()
        if self.tanggal_masuk is None:
            status_hadir = f"Belum Masuk (Hari ke-{durasi})"
            if self.perlu_verifikasi_ulang():
                return f"Sakit sejak {tgl_mulai} | {status_hadir} ⚠️ WAJIB VERIFIKASI SURAT SAKIT"
            return f"Sakit sejak {tgl_mulai} | {status_hadir}"
        else:
            tgl_masuk = self.tanggal_masuk.strftime("%d/%m/%Y")
            return f"Sakit {durasi} hari ({tgl_mulai} s/d Masuk {tgl_masuk})"

    def detail_lengkap(self):
        tgl_mulai = self.tanggal_mulai.strftime("%d-%m-%Y")
        tgl_masuk = self.tanggal_masuk.strftime("%d-%m-%Y") if self.tanggal_masuk else "Belum masuk kantor"
        durasi = self.hitung_durasi_sakit()
        return (
            f"Tanggal Mulai Sakit: {tgl_mulai}\n"
            f"Tanggal Masuk Kantor: {tgl_masuk}\n"
            f"Total Durasi Sakit: {durasi} hari\n"
            f"Keluhan Awal: {self.keterangan_awal}\n"
            f"Verifikasi Surat Dokter: {self.surat_dokter}"
        )