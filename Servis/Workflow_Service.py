#Dalam File ini terdapat modul Pengkonsidian dan Perulangan 
# Pengkondisian 
#Dalam bagian ini menentukan siapa yang berhak untuk mengambil keputusan
def cek_penyetuju(dokumen):
    if hasattr(dokumen, "jumlah_uang"):
        if dokumen.jumlah_uang > 5000000: #Jumlah diatas 5Jt yang berhak mengambil keputusan adalah Direktur
            return "Direktur"
        elif dokumen.jumlah_uang >= 1000000: #Jumlah diatas 1Jt~5Jt yang berhak mengambil keputusan adalah Manajer
            return "Manajer"
        else:
            return "Supervisor" #Untuk jumlah 50Rb~1Jt akan diambil oleh Supervisor

    elif hasattr(dokumen, "lama_cuti"):
        if dokumen.lama_cuti > 3: #Cuti diatas 3hari akan diambil oleh ManajerHRD
            return "Manajer HRD"
        else:                     #Cuti kurang dari 3hari diambil oleh Ketua Tim
            return "Ketua Tim"

    elif hasattr(dokumen, "lama_izin"):
        if dokumen.kategori_izin == "Hal Urgent" or dokumen.lama_izin > 2:
            return "Manajer HRD" #Izin lebih dari 2hari diambil oleh ManajerHRD
        else:
            return "Supervisor"#Izin kurang dari 2hari diambil oleh Supervisor

    elif hasattr(dokumen, "tanggal_masuk"):  # Khusus Surat Sakit
        if dokumen.hitung_durasi_sakit() > 3:
            return "Manajer HRD (Wajib Surat Dokter)"#Sakit diatas 3hari memerlukan surat sakit dan akan diampu oleh ManajerHRD  
        else: 
            return "Supervisor / HRD"#Sakit kurang dari 3hari akan diampu oleh Supervisor/HRD

    return "Admin"


# Perulangan
def hitung_cuti_orang(nama_pemohon, daftar_antrean, daftar_arsip):#Berfungsi untuk menghitung berapa kali sudah mengajukan cuti
    total_cuti = 0
    semua_dokumen = daftar_antrean + daftar_arsip #Penggabungan Data yang menunggu dan yang sudah

    for dok in semua_dokumen: #Memeriksa tiga syarat dokumen, jika syarat terpenuhi maka cuti +1
        if hasattr(dok, "lama_cuti") and dok.pemohon.strip().lower() == nama_pemohon.strip().lower():
            if dok.lihat_status() != "Ditolak":
                total_cuti += 1
    return total_cuti


# Perulangan
def cari_arsip(daftar_dokumen, kata_kunci): #Mencari objek dalam list daftar_dokumen menggunakan 'for'
    hasil = []
    for dokumen in daftar_dokumen: #Mengecek kata_kunci yang ditulis pengguna terdapat dalam dokumen.judul atau dokumen.pemohon
        if kata_kunci.lower() in dokumen.judul.lower() or kata_kunci.lower() in dokumen.pemohon.lower():
            hasil.append(dokumen)
    return hasil