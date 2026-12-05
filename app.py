
"""
SmartKost - Aplikasi Manajemen Keuangan Anak Kost
Tugas DDP (Dasar-Dasar Pemrograman)
 
Fitur:
1. Dashboard
2. Transaksi Keuangan
3. Anggaran Bulanan
4. Laporan Keuangan
 
Cara menjalankan:
    pip install streamlit pandas
    streamlit run app.py
"""
 
import os
from datetime import date

import pandas as pd
import streamlit as st

# =================================
# TEMA PINK SOFT SMARTKOS 🎀
# =================================

st.markdown("""
<style>

/* Background utama */
.stApp {
    background-color: #FFF5F8;
}

/* Sidebar pink */
[data-testid="stSidebar"] {
    background-color: #F8C8DC;
}

/* Tulisan sidebar */
[data-testid="stSidebar"] * {
    color: #793B57 !important;
}

/* Judul */
h1 {
    color: #C45B83;
    font-weight: bold;
}

h2, h3 {
    color: #D4779A;
}

/* Tulisan */
p, label {
    color: #604653;
}

/* Tombol pink */
.stButton > button {
    background-color: #EFA9C4;
    color: white;
    border-radius: 12px;
    border: none;
    font-weight: bold;
}

/* Efek tombol */
.stButton > button:hover {
    background-color: #D4779A;
    color: white;
    border: none;
}

/* Kotak input */
.stTextInput input,
.stNumberInput input {
    border-radius: 10px;
    border: 1px solid #F0B6CD;
}

/* Kartu informasi */
[data-testid="stMetric"] {
    background-color: #FFFFFF;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #F7D6E2;
    box-shadow: 0 3px 10px rgba(220, 150, 180, 0.15);
}

/* Garis pembatas */
hr {
    border-color: #F3C5D7;
}

</style>
""", unsafe_allow_html=True)

# ======================================================================
# KONFIGURASI
# ======================================================================
st.set_page_config(page_title="SmartKost", page_icon="🏠", layout="wide")

FOLDER_DATA = "data"
FILE_TRANSAKSI = os.path.join(FOLDER_DATA, "transaksi.csv")
FILE_ANGGARAN = os.path.join(FOLDER_DATA, "anggaran.csv")

KOLOM_TRANSAKSI = ["id", "tanggal", "jenis", "kategori", "keterangan", "jumlah"]
KOLOM_ANGGARAN = ["bulan", "kategori", "batas"]

KATEGORI_PEMASUKAN = ["Uang Saku", "Beasiswa", "Gaji / Kerja Sampingan", "Lainnya"]
KATEGORI_PENGELUARAN = [
    "Makanan & Minuman",
    "Sewa Kost",
    "Listrik & Air",
    "Transportasi",
    "Pulsa & Internet",
    "Kuliah & Buku",
    "Laundry",
    "Hiburan",
    "Kesehatan",
    "Lainnya",
]

NAMA_BULAN = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]


# ======================================================================
# FUNGSI BANTU
# ======================================================================
def rupiah(angka):
    """Mengubah angka menjadi format Rupiah, contoh: Rp 1.500.000"""
    angka = int(round(angka))
    teks = f"{abs(angka):,}".replace(",", ".")
    return f"-Rp {teks}" if angka < 0 else f"Rp {teks}"


def label_bulan(kode):
    """Mengubah '2026-12' menjadi 'Desember 2026'"""
    tahun, bulan = kode.split("-")
    return f"{NAMA_BULAN[int(bulan) - 1]} {tahun}"


def muat_transaksi():
    """Membaca data transaksi dari file CSV."""
    os.makedirs(FOLDER_DATA, exist_ok=True)
    if not os.path.exists(FILE_TRANSAKSI):
        pd.DataFrame(columns=KOLOM_TRANSAKSI).to_csv(FILE_TRANSAKSI, index=False)
    df = pd.read_csv(FILE_TRANSAKSI)
    df["tanggal"] = pd.to_datetime(df["tanggal"])
    df["jumlah"] = df["jumlah"].astype(float)
    df["bulan"] = df["tanggal"].dt.strftime("%Y-%m")
    return df


def simpan_transaksi(df):
    """Menyimpan data transaksi ke file CSV."""
    df = df[KOLOM_TRANSAKSI].copy()
    df["tanggal"] = pd.to_datetime(df["tanggal"]).dt.strftime("%Y-%m-%d")
    df.to_csv(FILE_TRANSAKSI, index=False)


def muat_anggaran():
    """Membaca data anggaran dari file CSV."""
    os.makedirs(FOLDER_DATA, exist_ok=True)
    if not os.path.exists(FILE_ANGGARAN):
        pd.DataFrame(columns=KOLOM_ANGGARAN).to_csv(FILE_ANGGARAN, index=False)
    df = pd.read_csv(FILE_ANGGARAN)
    df["batas"] = df["batas"].astype(float)
    return df


def simpan_anggaran(df):
    df.to_csv(FILE_ANGGARAN, index=False)


def daftar_bulan(df):
    """Daftar bulan yang tersedia (termasuk bulan ini), terbaru di atas."""
    bulan_ini = date.today().strftime("%Y-%m")
    kumpulan = set(df["bulan"].unique()) if not df.empty else set()
    kumpulan.add(bulan_ini)
    return sorted(kumpulan, reverse=True)


def hitung_ringkasan(df):
    """Mengembalikan (total pemasukan, total pengeluaran, selisih)."""
    pemasukan = df.loc[df["jenis"] == "Pemasukan", "jumlah"].sum()
    pengeluaran = df.loc[df["jenis"] == "Pengeluaran", "jumlah"].sum()
    return pemasukan, pengeluaran, pemasukan - pengeluaran


def pengeluaran_per_kategori(df):
    """Total pengeluaran dikelompokkan per kategori."""
    data = df[df["jenis"] == "Pengeluaran"]
    return data.groupby("kategori")["jumlah"].sum().sort_values(ascending=False)


def tampilkan_tabel(df):
    """Menampilkan tabel transaksi dengan format yang rapi."""
    tabel = df.sort_values("tanggal", ascending=False).copy()
    tabel["tanggal"] = tabel["tanggal"].dt.strftime("%d-%m-%Y")
    tabel["jumlah"] = tabel["jumlah"].apply(rupiah)
    st.dataframe(
        tabel[["tanggal", "jenis", "kategori", "keterangan", "jumlah"]],
        hide_index=True,
    )


# ======================================================================
# HALAMAN 1: DASHBOARD
# ======================================================================
def halaman_dashboard(df_transaksi, df_anggaran):
    st.title("📊 Dashboard")
    st.caption("Ringkasan kondisi keuanganmu bulan ini.")

    if df_transaksi.empty:
        st.info("Belum ada data. Mulai catat transaksi di menu **Transaksi Keuangan**.")
        return

    bulan_list = daftar_bulan(df_transaksi)
    bulan = st.selectbox("Pilih bulan", bulan_list, format_func=label_bulan)
    df_bulan = df_transaksi[df_transaksi["bulan"] == bulan]

    # Saldo total dari seluruh transaksi
    _, _, saldo_total = hitung_ringkasan(df_transaksi)
    pemasukan, pengeluaran, selisih = hitung_ringkasan(df_bulan)

    kol1, kol2, kol3, kol4 = st.columns(4)
    kol1.metric("💰 Saldo Total", rupiah(saldo_total))
    kol2.metric("⬇️ Pemasukan", rupiah(pemasukan))
    kol3.metric("⬆️ Pengeluaran", rupiah(pengeluaran))
    kol4.metric("📈 Selisih Bulan Ini", rupiah(selisih))

    # Status anggaran bulan terpilih
    anggaran_bulan = df_anggaran[df_anggaran["bulan"] == bulan]
    total_batas = anggaran_bulan["batas"].sum()
    st.subheader("🎯 Status Anggaran")
    if total_batas > 0:
        persen = pengeluaran / total_batas
        st.progress(min(persen, 1.0))
        st.write(f"Terpakai **{rupiah(pengeluaran)}** dari total anggaran **{rupiah(total_batas)}** ({persen * 100:.0f}%)")
        if persen >= 1:
            st.error("⚠️ Pengeluaran sudah melebihi total anggaran!")
        elif persen >= 0.8:
            st.warning("Hati-hati, pengeluaran sudah lebih dari 80% anggaran.")
        else:
            st.success("Pengeluaran masih aman 👍")
    else:
        st.info("Belum ada anggaran untuk bulan ini. Atur di menu **Anggaran Bulanan**.")

    # Grafik
    kiri, kanan = st.columns(2)
    with kiri:
        st.subheader("Pengeluaran per Kategori")
        per_kategori = pengeluaran_per_kategori(df_bulan)
        if per_kategori.empty:
            st.write("Belum ada pengeluaran bulan ini.")
        else:
            st.bar_chart(per_kategori)
    with kanan:
        st.subheader("Tren Harian")
        harian = (
            df_bulan.assign(hari=df_bulan["tanggal"].dt.day)
            .pivot_table(index="hari", columns="jenis", values="jumlah", aggfunc="sum", fill_value=0)
        )
        if harian.empty:
            st.write("Belum ada data.")
        else:
            st.line_chart(harian)

    st.subheader("🕒 5 Transaksi Terakhir")
    tampilkan_tabel(df_transaksi.sort_values("tanggal", ascending=False).head(5))


# ======================================================================
# HALAMAN 2: TRANSAKSI KEUANGAN
# ======================================================================
def halaman_transaksi(df_transaksi):
    st.title("💸 Transaksi Keuangan")

    tab_tambah, tab_riwayat = st.tabs(["➕ Tambah Transaksi", "📋 Riwayat Transaksi"])

    # ---- Tab tambah transaksi ----
    with tab_tambah:
        jenis = st.radio("Jenis transaksi", ["Pengeluaran", "Pemasukan"], horizontal=True)
        kategori_pilihan = KATEGORI_PENGELUARAN if jenis == "Pengeluaran" else KATEGORI_PEMASUKAN

        with st.form("form_transaksi", clear_on_submit=True):
            kol1, kol2 = st.columns(2)
            tanggal = kol1.date_input("Tanggal", value=date.today())
            kategori = kol2.selectbox("Kategori", kategori_pilihan)
            jumlah = st.number_input("Jumlah (Rp)", min_value=0, step=5000)
            keterangan = st.text_input("Keterangan", placeholder="Contoh: Makan siang warteg")
            kirim = st.form_submit_button("Simpan Transaksi")

        if kirim:
            if jumlah <= 0:
                st.error("Jumlah harus lebih dari 0.")
            else:
                id_baru = int(df_transaksi["id"].max()) + 1 if not df_transaksi.empty else 1
                baris = pd.DataFrame([{
                    "id": id_baru,
                    "tanggal": pd.to_datetime(tanggal),
                    "jenis": jenis,
                    "kategori": kategori,
                    "keterangan": keterangan.strip() or "-",
                    "jumlah": float(jumlah),
                }])
                gabungan = pd.concat([df_transaksi[KOLOM_TRANSAKSI], baris], ignore_index=True)
                simpan_transaksi(gabungan)
                st.success(f"{jenis} sebesar {rupiah(jumlah)} berhasil disimpan!")
                st.rerun()

    # ---- Tab riwayat transaksi ----
    with tab_riwayat:
        if df_transaksi.empty:
            st.info("Belum ada transaksi.")
            return

        kol1, kol2, kol3 = st.columns(3)
        bulan = kol1.selectbox("Bulan", ["Semua"] + daftar_bulan(df_transaksi),
                               format_func=lambda x: x if x == "Semua" else label_bulan(x))
        jenis_filter = kol2.selectbox("Jenis", ["Semua", "Pemasukan", "Pengeluaran"])
        kategori_filter = kol3.selectbox("Kategori", ["Semua"] + sorted(df_transaksi["kategori"].unique()))

        hasil = df_transaksi.copy()
        if bulan != "Semua":
            hasil = hasil[hasil["bulan"] == bulan]
        if jenis_filter != "Semua":
            hasil = hasil[hasil["jenis"] == jenis_filter]
        if kategori_filter != "Semua":
            hasil = hasil[hasil["kategori"] == kategori_filter]

        st.write(f"Menampilkan **{len(hasil)}** transaksi")
        tampilkan_tabel(hasil)

        # Hapus transaksi
        st.divider()
        st.subheader("🗑️ Hapus Transaksi")
        if hasil.empty:
            st.write("Tidak ada transaksi untuk dihapus.")
        else:
            opsi = hasil.sort_values("tanggal", ascending=False)
            pilihan = st.selectbox(
                "Pilih transaksi",
                opsi["id"].tolist(),
                format_func=lambda i: (
                    f"{opsi.loc[opsi['id'] == i, 'tanggal'].iloc[0].strftime('%d-%m-%Y')} | "
                    f"{opsi.loc[opsi['id'] == i, 'kategori'].iloc[0]} | "
                    f"{rupiah(opsi.loc[opsi['id'] == i, 'jumlah'].iloc[0])}"
                ),
            )
            if st.button("Hapus"):
                simpan_transaksi(df_transaksi[df_transaksi["id"] != pilihan])
                st.success("Transaksi berhasil dihapus.")
                st.rerun()


# ======================================================================
# HALAMAN 3: ANGGARAN BULANAN
# ======================================================================
def halaman_anggaran(df_transaksi, df_anggaran):
    st.title("🎯 Anggaran Bulanan")
    st.caption("Tentukan batas pengeluaran tiap kategori agar uang bulananmu tidak habis sebelum waktunya.")

    bulan = st.selectbox("Pilih bulan", daftar_bulan(df_transaksi), format_func=label_bulan)
    anggaran_bulan = df_anggaran[df_anggaran["bulan"] == bulan]
    batas_lama = dict(zip(anggaran_bulan["kategori"], anggaran_bulan["batas"]))

    # ---- Form atur anggaran ----
    with st.expander("✏️ Atur Anggaran", expanded=anggaran_bulan.empty):
        with st.form("form_anggaran"):
            input_batas = {}
            kolom = st.columns(2)
            for i, kategori in enumerate(KATEGORI_PENGELUARAN):
                input_batas[kategori] = kolom[i % 2].number_input(
                    kategori, min_value=0, step=10000,
                    value=int(batas_lama.get(kategori, 0)),
                    key=f"batas_{bulan}_{kategori}",
                )
            simpan = st.form_submit_button("Simpan Anggaran")

        if simpan:
            baru = pd.DataFrame([
                {"bulan": bulan, "kategori": k, "batas": float(v)}
                for k, v in input_batas.items() if v > 0
            ], columns=KOLOM_ANGGARAN)
            sisa = df_anggaran[df_anggaran["bulan"] != bulan]
            simpan_anggaran(pd.concat([sisa, baru], ignore_index=True))
            st.success("Anggaran berhasil disimpan!")
            st.rerun()

    # ---- Tampilkan realisasi vs anggaran ----
    st.subheader(f"Realisasi — {label_bulan(bulan)}")
    if anggaran_bulan.empty:
        st.info("Belum ada anggaran untuk bulan ini. Buka bagian **Atur Anggaran** di atas.")
        return

    df_bulan = df_transaksi[df_transaksi["bulan"] == bulan]
    realisasi = pengeluaran_per_kategori(df_bulan)

    baris_tabel = []
    for _, baris in anggaran_bulan.iterrows():
        kategori, batas = baris["kategori"], baris["batas"]
        terpakai = realisasi.get(kategori, 0)
        persen = terpakai / batas if batas > 0 else 0

        st.write(f"**{kategori}** — {rupiah(terpakai)} / {rupiah(batas)}")
        st.progress(min(persen, 1.0))
        if persen >= 1:
            st.error(f"Melebihi anggaran {rupiah(terpakai - batas)}!")
        elif persen >= 0.8:
            st.warning(f"Hampir habis ({persen * 100:.0f}%), sisa {rupiah(batas - terpakai)}")

        baris_tabel.append({
            "Kategori": kategori,
            "Anggaran": rupiah(batas),
            "Terpakai": rupiah(terpakai),
            "Sisa": rupiah(batas - terpakai),
            "Status": "Melebihi" if persen >= 1 else ("Waspada" if persen >= 0.8 else "Aman"),
        })

    st.subheader("Ringkasan Anggaran")
    st.dataframe(pd.DataFrame(baris_tabel), hide_index=True)

    # Pengeluaran yang belum punya anggaran
    tanpa_anggaran = [k for k in realisasi.index if k not in batas_lama]
    if tanpa_anggaran:
        st.info("Kategori dengan pengeluaran tetapi belum dianggarkan: " + ", ".join(tanpa_anggaran))


# ======================================================================
# HALAMAN 4: LAPORAN KEUANGAN
# ======================================================================
def halaman_laporan(df_transaksi):
    st.title("📑 Laporan Keuangan")

    if df_transaksi.empty:
        st.info("Belum ada data untuk dibuat laporan.")
        return

    tgl_min = df_transaksi["tanggal"].min().date()
    tgl_max = max(df_transaksi["tanggal"].max().date(), date.today())

    kol1, kol2 = st.columns(2)
    awal = kol1.date_input("Dari tanggal", value=tgl_min, min_value=tgl_min, max_value=tgl_max)
    akhir = kol2.date_input("Sampai tanggal", value=tgl_max, min_value=tgl_min, max_value=tgl_max)

    if awal > akhir:
        st.error("Tanggal awal tidak boleh melebihi tanggal akhir.")
        return

    mask = (df_transaksi["tanggal"].dt.date >= awal) & (df_transaksi["tanggal"].dt.date <= akhir)
    df_periode = df_transaksi[mask]

    if df_periode.empty:
        st.warning("Tidak ada transaksi pada periode ini.")
        return

    pemasukan, pengeluaran, selisih = hitung_ringkasan(df_periode)

    st.subheader(f"Periode {awal.strftime('%d-%m-%Y')} s/d {akhir.strftime('%d-%m-%Y')}")
    k1, k2, k3 = st.columns(3)
    k1.metric("Total Pemasukan", rupiah(pemasukan))
    k2.metric("Total Pengeluaran", rupiah(pengeluaran))
    k3.metric("Surplus / Defisit", rupiah(selisih))

    if selisih >= 0:
        st.success("Keuanganmu pada periode ini **surplus**. Pertahankan! 🎉")
    else:
        st.error("Keuanganmu pada periode ini **defisit**. Coba kurangi pengeluaran.")

    # Rekap per kategori
    kiri, kanan = st.columns(2)
    with kiri:
        st.subheader("Pengeluaran per Kategori")
        per_kategori = pengeluaran_per_kategori(df_periode)
        if per_kategori.empty:
            st.write("Tidak ada pengeluaran.")
        else:
            rekap = per_kategori.reset_index()
            rekap.columns = ["Kategori", "Total"]
            rekap["Persentase"] = (rekap["Total"] / rekap["Total"].sum() * 100).round(1).astype(str) + "%"
            rekap["Total"] = rekap["Total"].apply(rupiah)
            st.dataframe(rekap, hide_index=True)
            st.write(f"Pengeluaran terbesar: **{per_kategori.index[0]}** ({rupiah(per_kategori.iloc[0])})")
    with kanan:
        st.subheader("Pemasukan per Kategori")
        masuk = df_periode[df_periode["jenis"] == "Pemasukan"].groupby("kategori")["jumlah"].sum()
        if masuk.empty:
            st.write("Tidak ada pemasukan.")
        else:
            st.bar_chart(masuk)

    # Rekap per bulan
    st.subheader("Rekap per Bulan")
    rekap_bulan = df_periode.pivot_table(
        index="bulan", columns="jenis", values="jumlah", aggfunc="sum", fill_value=0
    )
    for kolom in ["Pemasukan", "Pengeluaran"]:
        if kolom not in rekap_bulan.columns:
            rekap_bulan[kolom] = 0
    rekap_bulan["Selisih"] = rekap_bulan["Pemasukan"] - rekap_bulan["Pengeluaran"]
    st.bar_chart(rekap_bulan[["Pemasukan", "Pengeluaran"]])

    tampil = rekap_bulan.copy()
    tampil.index = [label_bulan(b) for b in tampil.index]
    st.dataframe(tampil.map(rupiah))

    # Detail transaksi + unduh
    st.subheader("Detail Transaksi")
    tampilkan_tabel(df_periode)

    csv = df_periode[KOLOM_TRANSAKSI].sort_values("tanggal").to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Unduh Laporan (CSV)",
        data=csv,
        file_name=f"laporan_smartkost_{awal}_{akhir}.csv",
        mime="text/csv",
    )


# ======================================================================
# PROGRAM UTAMA
# ======================================================================
def main():
    df_transaksi = muat_transaksi()
    df_anggaran = muat_anggaran()

    st.sidebar.title("🏠 SmartKost")
    st.sidebar.caption("Kelola uang kost-mu dengan cerdas")
    menu = st.sidebar.radio(
        "Menu",
        ["Dashboard", "Transaksi Keuangan", "Anggaran Bulanan", "Laporan Keuangan"],
    )
    st.sidebar.divider()
    st.sidebar.caption("Tugas DDP • Python & Streamlit")

    if menu == "Dashboard":
        halaman_dashboard(df_transaksi, df_anggaran)
    elif menu == "Transaksi Keuangan":
        halaman_transaksi(df_transaksi)
    elif menu == "Anggaran Bulanan":
        halaman_anggaran(df_transaksi, df_anggaran)
    else:
        halaman_laporan(df_transaksi)


if __name__ == "__main__":
    main()
