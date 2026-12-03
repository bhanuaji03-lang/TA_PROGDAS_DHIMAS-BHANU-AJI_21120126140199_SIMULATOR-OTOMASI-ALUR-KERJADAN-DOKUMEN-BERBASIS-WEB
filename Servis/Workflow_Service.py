# Pengkondisian
def cek_penyetuju(dokumen):
    if hasattr(dokumen, "jumlah_uang"):
        if dokumen.jumlah_uang > 5000000:
            return "Direktur"
        elif dokumen.jumlah_uang >= 1000000:
            return "Manajer"
        else:
            return "Supervisor"

    elif hasattr(dokumen, "lama_cuti"):
        if dokumen.lama_cuti > 3:
            return "Manajer HRD"
        else:
            return "Ketua Tim"

    elif hasattr(dokumen, "lama_izin"):
        if dokumen.kategori_izin == "Hal Urgent" or dokumen.lama_izin > 2:
            return "Manajer HRD"
        else:
            return "Supervisor"

    elif hasattr(dokumen, "tanggal_masuk"):  # Khusus Surat Sakit
        if dokumen.hitung_durasi_sakit() > 3:
            return "Manajer HRD (Wajib Surat Dokter)"
        else:
            return "Supervisor / HRD"

    return "Admin"


# Perulangan
def hitung_cuti_orang(nama_pemohon, daftar_antrean, daftar_arsip):
    total_cuti = 0
    semua_dokumen = daftar_antrean + daftar_arsip

    for dok in semua_dokumen:
        if hasattr(dok, "lama_cuti") and dok.pemohon.strip().lower() == nama_pemohon.strip().lower():
            if dok.lihat_status() != "Ditolak":
                total_cuti += 1
    return total_cuti


# Perulangan
def cari_arsip(daftar_dokumen, kata_kunci):
    hasil = []
    for dokumen in daftar_dokumen:
        if kata_kunci.lower() in dokumen.judul.lower() or kata_kunci.lower() in dokumen.pemohon.lower():
            hasil.append(dokumen)
    return hasil