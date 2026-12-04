import streamlit as st
import base64
import os
import json
from datetime import datetime, date
from models.Document import PengajuanDana, SuratCuti, SuratIzin, SuratSakit
from Struktur.Queue_dan_History import AntreanDokumen, RiwayatAktivitas
from Servis.Workflow_Service import cek_penyetuju, hitung_cuti_orang, cari_arsip

# PENGATURAN HALAMAN & IKON TAB BROWSER
ikon_tab = "assets/logo.jpg" if os.path.exists("assets/logo.jpg") else "📄"
st.set_page_config(
    page_title="Sistem Otomasi Dokumen",
    page_icon=ikon_tab,
    layout="wide"
)

# FUNGSI BACKGROUND + OVERLAY  
def pasang_background(path_gambar):
    if os.path.exists(path_gambar):
        with open(path_gambar, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        st.markdown(
            f"""
            <style>
            .stApp {{
                background-image: linear-gradient(rgba(15, 23, 42, 0.82), rgba(15, 23, 42, 0.88)),
                                  url("data:image/png;base64,{data}");
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )

pasang_background("assets/background.jpg")
# LOGO JADI EMPAT 
st.markdown(
    """
    <style>
    [data-testid="stImage"] img {
        width: 85px !important;
        height: 85px !important;
        object-fit: cover;
        border-radius: 0px;  /* 0px = kotak siku tajam, ubah ke 12px kalau mau agak melengkung */
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Menyimpan data di memori sesi
if "antrean" not in st.session_state:
    st.session_state.antrean = AntreanDokumen()
if "riwayat" not in st.session_state:
    st.session_state.riwayat = RiwayatAktivitas()
if "arsip" not in st.session_state:
    st.session_state.arsip = []
if "nomor_urut" not in st.session_state:
    st.session_state.nomor_urut = 0
    
FILE_JSON = "data_sistem.json"

def simpan_json():
    data = {
        "antrean": [vars(d) for d in st.session_state.antrean.daftar_antrean],
        "arsip": [vars(d) for d in st.session_state.arsip],
        "riwayat": st.session_state.riwayat.tumpukan_log,
        "nomor_urut": st.session_state.nomor_urut
    }
    with open(FILE_JSON, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, default=str)

def muat_json():
    if not os.path.exists(FILE_JSON):
        return
    with open(FILE_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    st.session_state.riwayat.tumpukan_log = data.get("riwayat", [])
    st.session_state.nomor_urut = data.get("nomor_urut", 0)

    for kelompok, target in [("antrean", st.session_state.antrean.daftar_antrean), ("arsip", st.session_state.arsip)]:
        for d in data.get(kelompok, []):
            if "jumlah_uang" in d:
                obj = PengajuanDana(d["id_dokumen"], d["judul"], d["pemohon"], d["jumlah_uang"])
            elif "cuti_ke" in d:
                obj = SuratCuti(d["id_dokumen"], d["judul"], d["pemohon"], date.fromisoformat(d["tanggal_mulai"]), date.fromisoformat(d["tanggal_selesai"]), d["penjelasan"], d["cuti_ke"])
            elif "kategori_izin" in d:
                obj = SuratIzin(d["id_dokumen"], d["judul"], d["pemohon"], d["kategori_izin"], d["keterangan"], date.fromisoformat(d["tanggal_mulai"]), date.fromisoformat(d["tanggal_selesai"]))
            else:
                obj = SuratSakit(d["id_dokumen"], d["judul"], d["pemohon"], date.fromisoformat(d["tanggal_mulai"]), d["keterangan_awal"])
                obj.tanggal_masuk = date.fromisoformat(d["tanggal_masuk"]) if d.get("tanggal_masuk") else None
                obj.surat_dokter_terverifikasi = d.get("surat_dokter_terverifikasi", False)

            obj._Dokumen__status = d["_Dokumen__status"]
            obj.penyetuju = d["penyetuju"]
            obj.waktu_pengajuan = d["waktu_pengajuan"]
            obj.waktu_proses = d["waktu_proses"]
            target.append(obj)

if "sudah_muat" not in st.session_state:
    muat_json()
    st.session_state.sudah_muat = True


# POP-UP 1: FORM TAMBAH DOKUMEN
@st.dialog("➕ Ajukan Dokumen Baru")
def popup_tambah_dokumen():
    jenis_dokumen = st.selectbox(
        "Jenis Dokumen",
        ["Pengajuan Dana", "Surat Cuti", "Surat Izin", "Surat Sakit"]
    )
    judul = st.text_input("Judul Dokumen")
    pemohon = st.text_input("Nama Pemohon")

    kuota_mentok = False  # Penanda apakah kuota cuti sudah 10/10

    if jenis_dokumen == "Pengajuan Dana":
        jumlah_uang = st.number_input("Nominal Dana (Rp)", min_value=50000, step=50000)

    elif jenis_dokumen == "Surat Cuti":
        sudah_cuti = 0
        if pemohon.strip() != "":
            sudah_cuti = hitung_cuti_orang(
                pemohon,
                st.session_state.antrean.daftar_antrean,
                st.session_state.arsip
            )
            if sudah_cuti >= 3:
                kuota_mentok = True
                st.error(f"🚫 Kuota cuti **{pemohon}** sudah mentok (**3 / 3 kali**)! Tidak bisa mengajukan cuti lagi.")
            else:
                st.info(f"Info Kuota Cuti **{pemohon}**: Sudah terpakai **{sudah_cuti} / 3 kali** (Sisa: {3 - sudah_cuti} kali)")

        col1, col2 = st.columns(2)
        tanggal_mulai = col1.date_input("Mulai Cuti", value=date.today(), disabled=kuota_mentok)
        tanggal_selesai = col2.date_input("Selesai Cuti", value=date.today(), disabled=kuota_mentok)
        penjelasan = st.text_area(
            "Penjelasan Singkat Cuti",
            placeholder="Contoh: Keperluan acara keluarga",
            disabled=kuota_mentok
        )

    elif jenis_dokumen == "Surat Izin":
        kategori_izin = st.selectbox("Kategori Izin", ["Hal Urgent", "Izin Lainnya"])
        col1, col2 = st.columns(2)
        tanggal_mulai = col1.date_input("Mulai Izin", value=date.today())
        tanggal_selesai = col2.date_input("Selesai Izin", value=date.today())
        keterangan = st.text_area("Keterangan Izin", placeholder="Jelaskan alasan izin secara singkat...")

    elif jenis_dokumen == "Surat Sakit":
        tanggal_mulai = st.date_input("Tanggal Mulai Sakit", value=date.today())
        keterangan_awal = st.text_input("Keluhan / Keterangan Awal", placeholder="Contoh: Demam tinggi, istirahat di rumah")
        st.info("ℹ️ Tidak perlu mengisi tanggal selesai. Status akan dipantau HRD hingga karyawan masuk kembali. Jika belum masuk > 3 hari, wajib verifikasi ulang dengan surat sakit.")

    # Tombol kirim otomatis nonaktif (disabled) kalau kuota cuti sudah mentok
    if st.button("Kirim ke Antrean", type="primary", use_container_width=True, disabled=kuota_mentok):
        if judul.strip() == "" or pemohon.strip() == "":
            st.error("Judul dan Nama Pemohon wajib diisi!")
            return

        if jenis_dokumen in ["Surat Cuti", "Surat Izin"] and tanggal_selesai < tanggal_mulai:
            st.error("Tanggal selesai tidak boleh sebelum tanggal mulai!")
            return

        if jenis_dokumen == "Surat Cuti":
            sudah_cuti = hitung_cuti_orang(
                pemohon,
                st.session_state.antrean.daftar_antrean,
                st.session_state.arsip
            )
            if sudah_cuti >= 10:
                st.error(f"Batas maksimal tercapai! {pemohon} sudah mengajukan cuti 10 kali.")
                return
            if penjelasan.strip() == "":
                st.error("Penjelasan singkat cuti wajib diisi!")
                return

        elif jenis_dokumen == "Surat Izin":
            if keterangan.strip() == "":
                st.error("Keterangan izin wajib diisi!")
                return

        id_baru = f"DOK-{st.session_state.nomor_urut}"
        st.session_state.nomor_urut += 1

        if jenis_dokumen == "Pengajuan Dana":
            dok_baru = PengajuanDana(id_baru, judul, pemohon, jumlah_uang)
        elif jenis_dokumen == "Surat Cuti":
            dok_baru = SuratCuti(id_baru, judul, pemohon, tanggal_mulai, tanggal_selesai, penjelasan, sudah_cuti + 1)
        elif jenis_dokumen == "Surat Izin":
            dok_baru = SuratIzin(id_baru, judul, pemohon, kategori_izin, keterangan, tanggal_mulai, tanggal_selesai)
        elif jenis_dokumen == "Surat Sakit":
            dok_baru = SuratSakit(id_baru, judul, pemohon, tanggal_mulai, keterangan_awal)

        st.session_state.antrean.masuk_antrean(dok_baru)
        waktu_skrg = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        st.session_state.riwayat.tambah_log(f"[{waktu_skrg}] Masuk: {id_baru} - {judul} ({pemohon})")
        simpan_json()
        st.rerun()


# POP-UP 2:  DETAIL LENGKAP DOKUMEN
@st.dialog("🔍 Detail Lengkap Dokumen")
def popup_detail_dokumen(dokumen):
    st.write(f"**ID Dokumen:** {dokumen.id_dokumen}")
    st.write(f"**Judul:** {dokumen.judul}")
    st.write(f"**Pemohon:** {dokumen.pemohon}")
    st.write(f"**Waktu Masuk:** {dokumen.waktu_pengajuan}")
    st.write(f"**Status:** {dokumen.lihat_status()} (Penyetuju: {dokumen.penyetuju})")
    st.divider()
    st.text(dokumen.detail_lengkap())


# POP-UP 3: UPDATE STATUS KARYAWAN SAKIT (VERIFIKASI & MASUK KANTOR) 
@st.dialog("🏥 Monitoring & Verifikasi Karyawan Sakit (HRD)")
def popup_kelola_sakit(dok_sakit):
    st.write(f"**Nama Karyawan:** {dok_sakit.pemohon} (`{dok_sakit.id_dokumen}`)")
    st.write(f"**Mulai Sakit:** {dok_sakit.tanggal_mulai.strftime('%d-%m-%Y')} (Durasi saat ini: **{dok_sakit.hitung_durasi_sakit()} hari**)")

    if dok_sakit.perlu_verifikasi_ulang():
        st.error("⚠️ Karyawan belum masuk lebih dari 3 hari! Wajib verifikasi ulang dengan Surat Keterangan Dokter.")

    st.subheader("1. Verifikasi Surat Sakit Dokter")
    file_surat = st.file_uploader("Upload Surat Dokter (PDF/JPG/PNG)", type=["pdf", "jpg", "jpeg", "png"])
    if st.button("Simpan Verifikasi Surat Sakit"):
        if file_surat is not None:
            dok_sakit.surat_dokter = f"Terverifikasi ({file_surat.name})"
            waktu_skrg = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
            st.session_state.riwayat.tambah_log(f"[{waktu_skrg}] Verifikasi Surat Sakit: {dok_sakit.id_dokumen} ({dok_sakit.pemohon})")
            simpan_json()
            st.rerun()
        else:
            st.warning("Pilih file surat dokter terlebih dahulu!")

    st.divider()

    st.subheader("2. Konfirmasi Sudah Masuk Kantor")
    tgl_masuk = st.date_input("Tanggal Kembali Masuk Kantor", value=date.today())
    if st.button("✅ Konfirmasi Masuk Kantor", type="primary"):
        if tgl_masuk < dok_sakit.tanggal_mulai:
            st.error("Tanggal masuk tidak boleh sebelum tanggal mulai sakit!")
        else:
            dok_sakit.lapor_masuk_kantor(tgl_masuk)
            waktu_skrg = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
            st.session_state.riwayat.tambah_log(f"[{waktu_skrg}] Masuk Kantor: {dok_sakit.pemohon} ({dok_sakit.id_dokumen})")
            simpan_json()
            st.rerun()


# POP-UP 4: LOG AKTIVITAS 
@st.dialog("📜 Log Aktivitas Sistem")
def popup_log_aktivitas():
    if st.button("Hapus Log Terakhir"):
        st.session_state.riwayat.hapus_log_terakhir()
        simpan_json()
        st.rerun()

    daftar_log = st.session_state.riwayat.tumpukan_log
    if len(daftar_log) > 0:
        for log in reversed(daftar_log):
            st.write(f"- {log}")
    else:
        st.write("Belum ada aktivitas tercatat.")


# HALAMAN UTAMA
header_kiri, header_kanan = st.columns([2.2, 1.2])
with header_kiri:
    if os.path.exists("assets/logo.jpg"):
        col_logo, col_judul = st.columns([0.4, 2.5])
        with col_logo:
            st.image("assets/logo.jpg", width=85)
        with col_judul:
            st.title("Otomasi Dokumen Kantor")
            st.caption(f"Tanggal Sistem: {datetime.now().strftime('%d %B %Y')}")
    else:
        st.title("📄 Otomasi Dokumen Kantor")
        st.caption(f"Tanggal Sistem: {datetime.now().strftime('%d %B %Y')}")

with header_kanan:
    st.write("")
    btn1, btn2 = st.columns(2)
    if btn1.button("➕ Ajukan Dokumen", type="primary", use_container_width=True):
        popup_tambah_dokumen()
    if btn2.button(f"📜 Log Aktivitas ({len(st.session_state.riwayat.tumpukan_log)})", use_container_width=True):
        popup_log_aktivitas()

# NOTIFIKASI HRD, KARYAWAN SAKIT YANG BELUM MASUK KANTOR
semua_dok = st.session_state.antrean.daftar_antrean + st.session_state.arsip
karyawan_sakit_aktif = [d for d in semua_dok if hasattr(d, "tanggal_masuk") and d.tanggal_masuk is None and d.lihat_status() != "Ditolak"]

if len(karyawan_sakit_aktif) > 0:
    st.divider()
    st.subheader("🏥 Belum Masuk Kantor")
    for dok_s in karyawan_sakit_aktif:
        durasi = dok_s.hitung_durasi_sakit()
        with st.container(border=True):
            c1, c2 = st.columns([3, 1])
            with c1:
                if dok_s.perlu_verifikasi_ulang():
                    st.error(f"🚨 **{dok_s.pemohon}** (`{dok_s.id_dokumen}`) sakit sejak **{dok_s.tanggal_mulai.strftime('%d-%m-%Y')}** (**Hari ke-{durasi}**) — **Belum masuk > 3 hari! Wajib verifikasi ulang dengan surat sakit.**")
                else:
                    st.warning(f"🩺 **{dok_s.pemohon}** (`{dok_s.id_dokumen}`) sakit sejak **{dok_s.tanggal_mulai.strftime('%d-%m-%Y')}** (**Hari ke-{durasi}**) — Status Surat Dokter: `{dok_s.surat_dokter}`")
            with c2:
                if st.button(f"⚙️ Kelola / Masuk ({dok_s.id_dokumen})", key=f"btn_sakit_{dok_s.id_dokumen}", use_container_width=True):
                    popup_kelola_sakit(dok_s)

st.divider()

# QUEUE
st.subheader("⏳ Antrean Persetujuan")
dok_depan = st.session_state.antrean.lihat_terdepan()

if dok_depan is not None:
    penyetuju = cek_penyetuju(dok_depan)
    with st.container(border=True):
        info_col, aksi_col = st.columns([2, 1.3])
        with info_col:
            st.markdown(f"**Antrean Terdepan:** `{dok_depan.id_dokumen}` — **{dok_depan.judul}** ({dok_depan.pemohon})")
            st.caption(f"{dok_depan.info_ringkas()} | Masuk: {dok_depan.waktu_pengajuan} | Penyetuju: **{penyetuju}**")

        with aksi_col:
            b1, b2, b3 = st.columns(3)
            if b1.button("🔍 Detail", use_container_width=True):
                popup_detail_dokumen(dok_depan)

            if b2.button("✅ Setujui", use_container_width=True):
                dok_selesai = st.session_state.antrean.keluar_antrean()
                dok_selesai.ubah_status("Disetujui", penyetuju)
                st.session_state.arsip.append(dok_selesai)
                st.session_state.riwayat.tambah_log(f"[{dok_selesai.waktu_proses}] Disetujui: {dok_selesai.id_dokumen} oleh {penyetuju}")
                simpan_json()
                st.rerun()

            if b3.button("❌ Tolak", use_container_width=True):
                dok_selesai = st.session_state.antrean.keluar_antrean()
                dok_selesai.ubah_status("Ditolak", penyetuju)
                st.session_state.arsip.append(dok_selesai)
                st.session_state.riwayat.tambah_log(f"[{dok_selesai.waktu_proses}] Ditolak: {dok_selesai.id_dokumen} oleh {penyetuju}")
                simpan_json()
                st.rerun()

    tabel_antrean = []
    for d in st.session_state.antrean.daftar_antrean:
        tabel_antrean.append({
            "ID": d.id_dokumen,
            "Waktu Masuk": d.waktu_pengajuan,
            "Judul": d.judul,
            "Pemohon": d.pemohon,
            "Ringkasan": d.info_ringkas(),
            "Penyetuju": cek_penyetuju(d)
        })
    st.table(tabel_antrean)
else:
    if os.path.exists("assets/kosong.png"):
        col_img, col_teks = st.columns([0.5, 3])
        with col_img:
            st.image("assets/kosong.png", width=110)
        with col_teks:
            st.info("Antrean saat ini kosong. Klik **➕ Ajukan Dokumen** di pojok kanan atas untuk membuat pengajuan baru.")
    else:
        st.info("Antrean kosong. Klik **➕ Ajukan Dokumen** di pojok kanan atas untuk membuat pengajuan baru.")

st.divider()

# ARSIP DOKUMEN SELESAI
st.subheader("📁 Arsip Dokumen Selesai")
cari_col, detail_col = st.columns([2.5, 1])
with cari_col:
    kata_kunci = st.text_input("Cari dokumen di arsip:", label_visibility="collapsed", placeholder="🔍 Cari judul atau nama pemohon...")

hasil_pencarian = cari_arsip(st.session_state.arsip, kata_kunci)

if len(hasil_pencarian) > 0:
    with detail_col:
        pilihan_id = st.selectbox("Pilih ID untuk lihat detail:", [d.id_dokumen for d in hasil_pencarian], label_visibility="collapsed")
        if st.button("🔍 Buka Detail Arsip", use_container_width=True):
            for d in hasil_pencarian:
                if d.id_dokumen == pilihan_id:
                    popup_detail_dokumen(d)
                    break

    tabel_arsip = []
    for d in hasil_pencarian:
        tabel_arsip.append({
            "ID": d.id_dokumen,
            "Waktu Masuk": d.waktu_pengajuan,
            "Waktu Selesai": d.waktu_proses,
            "Judul": d.judul,
            "Pemohon": d.pemohon,
            "Ringkasan": d.info_ringkas(),
            "Status": d.lihat_status(),
            "Penyetuju": d.penyetuju
        })
    st.table(tabel_arsip)
else:
    st.caption("Belum ada dokumen selesai di arsip.")