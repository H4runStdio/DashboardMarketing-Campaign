"""
Dashboard BI — Customer Personality Analysis (Modul 6, FR.IA.04A)
PT Santapan Nusantara Retail (fiktif)

Jalankan lokal :  pip install -r requirements.txt  lalu  streamlit run app.py
Sumber data    :  output/data_analitik.csv (hasil notebook Analisis_Marketing_Campaign.ipynb, Modul 5)
"""
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Dashboard Customer Personality", page_icon="📊", layout="wide")

DATA = Path(__file__).parent / "output" / "data_analitik.csv"
if not DATA.exists():                      # bila diunggah ke GitHub tanpa folder output/
    DATA = Path(__file__).parent / "data_analitik.csv"
MNT = ["MntWines", "MntFruits", "MntMeatProducts", "MntFishProducts", "MntSweetProducts", "MntGoldProds"]
LABEL_MNT = {"MntWines": "Wines", "MntFruits": "Fruits", "MntMeatProducts": "Meat",
             "MntFishProducts": "Fish", "MntSweetProducts": "Sweets", "MntGoldProds": "Gold"}
KANAL = {"NumWebPurchases": "Web", "NumCatalogPurchases": "Katalog", "NumStorePurchases": "Toko"}
CMP = ["AcceptedCmp1", "AcceptedCmp2", "AcceptedCmp3", "AcceptedCmp4", "AcceptedCmp5", "Response"]
SEGMEN = ["Bernilai Tinggi", "Menengah", "Sensitif Diskon", "Bernilai Rendah"]
WARNA = {"Bernilai Tinggi": "#1f4e79", "Menengah": "#2e86c1", "Sensitif Diskon": "#e67e22", "Bernilai Rendah": "#95a5a6"}


@st.cache_data
def muat_data() -> pd.DataFrame:
    d = pd.read_csv(DATA)
    d["Segmen"] = pd.Categorical(d["Segmen"], categories=SEGMEN, ordered=True)
    d["Kuartil_Income"] = pd.Categorical(d["Kuartil_Income"], categories=["Q1", "Q2", "Q3", "Q4"], ordered=True)
    d["Riwayat_Cmp"] = np.where(d["Pernah_Terima_Cmp"] == 1, "Pernah terima kampanye", "Belum pernah")
    return d


if not DATA.exists():
    st.error("File output/data_analitik.csv tidak ditemukan. Jalankan notebook sampai Modul 5, "
             "lalu letakkan folder output/ di samping app.py.")
    st.stop()

df = muat_data()

# ------------------------------------------------------------------ FILTER
with st.sidebar:
    st.header("Filter")
    f_segmen = st.multiselect("Segmen", SEGMEN, default=SEGMEN)
    f_pend = st.multiselect("Pendidikan", ["Dasar", "Sarjana", "Magister", "Doktor"],
                            default=["Dasar", "Sarjana", "Magister", "Doktor"])
    opsi_anak = sorted(df["Anak"].unique().tolist())
    f_anak = st.multiselect("Jumlah anak di rumah", opsi_anak, default=opsi_anak)
    inc_min, inc_max = int(df["Income"].min()), int(df["Income"].max())
    f_income = st.slider("Rentang Income", inc_min, inc_max, (inc_min, inc_max), step=1000)
    st.caption("Semua KPI dan grafik mengikuti filter. Sumber: output/data_analitik.csv")

d = df[df["Segmen"].isin(f_segmen) & df["Pendidikan"].isin(f_pend)
       & df["Anak"].isin(f_anak) & df["Income"].between(*f_income)]

st.title("Dashboard Customer Personality Analysis")
st.caption("PT Santapan Nusantara Retail (fiktif) · hubungan People – Product – Promotion – Place")

if d.empty:
    st.warning("Tidak ada pelanggan untuk kombinasi filter ini. Longgarkan filter di sidebar.")
    st.stop()

# ------------------------------------------------------------------ KPI
rr = d["Response"].mean()
k = st.columns(6)
k[0].metric("Jumlah pelanggan", f"{len(d):,}", f"{len(d) / len(df):.0%} dari total", delta_color="off")
k[1].metric("Total nilai belanja (2 thn)", f"{d['Total_Belanja'].sum():,.0f}",
            f"{d['Total_Belanja'].sum() / df['Total_Belanja'].sum():.0%} dari total", delta_color="off")
k[2].metric("Median belanja / pelanggan", f"{d['Total_Belanja'].median():,.0f}")
k[3].metric("Response rate kampanye terakhir", f"{rr:.1%}",
            f"{(rr - df['Response'].mean()) * 100:+.1f} poin vs semua pelanggan", delta_color="off")
k[4].metric("Pernah menerima kampanye 1–5", f"{d['Pernah_Terima_Cmp'].mean():.1%}")
k[5].metric("Rata-rata kunjungan web / bulan", f"{d['NumWebVisitsMonth'].mean():.1f}")

tab_people, tab_product, tab_promo, tab_place, tab_segmen, tab_catatan = st.tabs(
    ["👥 People", "🛒 Product", "📣 Promotion", "🏬 Place", "🧩 Segmen & Target", "📝 Catatan"])

# ------------------------------------------------------------------ PEOPLE
with tab_people:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Profil seperti apa yang belanjanya terbesar?")
        g = (d.groupby(["Kuartil_Income", "Anak"], observed=True)["Total_Belanja"].median()
             .reset_index().assign(Anak=lambda x: x["Anak"].astype(str)))
        fig = px.bar(g, x="Kuartil_Income", y="Total_Belanja", color="Anak", barmode="group",
                     labels={"Total_Belanja": "Median total belanja", "Kuartil_Income": "Kuartil pendapatan",
                             "Anak": "Jumlah anak"},
                     color_discrete_sequence=px.colors.sequential.Blues_r)
        st.plotly_chart(fig, width="stretch")
        st.caption("Belanja naik tajam dengan pendapatan dan turun dengan jumlah anak, di setiap kuartil.")
    with c2:
        st.subheader("Seberapa kuat hubungan pendapatan dengan belanja?")
        fig = px.scatter(d, x="Income", y="Total_Belanja", color="Segmen", color_discrete_map=WARNA, opacity=.6,
                         hover_data=["Anak", "Pendidikan"], category_orders={"Segmen": SEGMEN})
        st.plotly_chart(fig, width="stretch")
        rho = d[["Income", "Total_Belanja"]].corr(method="spearman").iloc[0, 1] if len(d) > 2 else np.nan
        st.caption(f"Korelasi Spearman Income–Total_Belanja = {rho:.2f} (asosiasi, bukan sebab-akibat).")

# ------------------------------------------------------------------ PRODUCT
with tab_product:
    c1, c2 = st.columns([3, 2])
    with c1:
        st.subheader("Kategori produk apa yang dominan di tiap segmen?")
        p = d.groupby("Segmen", observed=True)[MNT].sum().rename(columns=LABEL_MNT)
        p = (p.div(p.sum(axis=1), axis=0) * 100).reset_index().melt(id_vars="Segmen", var_name="Kategori", value_name="Porsi")
        fig = px.bar(p, y="Segmen", x="Porsi", color="Kategori", orientation="h", text_auto=".0f",
                     labels={"Porsi": "Porsi nilai belanja (%)"}, category_orders={"Segmen": SEGMEN},
                     color_discrete_sequence=px.colors.qualitative.Safe)
        st.plotly_chart(fig, width="stretch")
    with c2:
        st.subheader("Kontribusi nilai tiap kategori")
        t = d[MNT].sum().rename(LABEL_MNT).sort_values().reset_index()
        t.columns = ["Kategori", "Nilai"]
        fig = px.bar(t, x="Nilai", y="Kategori", orientation="h", text_auto=",.0f")
        st.plotly_chart(fig, width="stretch")
    st.caption("Wines dan Meat menyumbang sebagian besar nilai belanja; porsi Gold paling tinggi pada segmen Bernilai Rendah.")

# ------------------------------------------------------------------ PROMOTION
with tab_promo:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Segmen mana yang paling responsif terhadap tiap kampanye?")
        a = (d.groupby("Segmen", observed=True)[CMP].mean() * 100).reset_index().melt(
            id_vars="Segmen", var_name="Kampanye", value_name="Persen")
        a["Kampanye"] = a["Kampanye"].str.replace("AcceptedCmp", "Cmp ").str.replace("Response", "Terakhir")
        fig = px.bar(a, x="Kampanye", y="Persen", color="Segmen", barmode="group", color_discrete_map=WARNA,
                     labels={"Persen": "% pelanggan menerima"}, category_orders={"Segmen": SEGMEN})
        st.plotly_chart(fig, width="stretch")
    with c2:
        st.subheader("Apakah riwayat kampanye memprediksi respons?")
        r = d.dropna(subset=["Response"]).groupby("Total_Cmp")["Response"].agg(["mean", "size"]).reset_index()
        r["mean"] *= 100
        fig = px.bar(r, x="Total_Cmp", y="mean", text="size",
                     labels={"Total_Cmp": "Jumlah kampanye 1–5 yang pernah diterima", "mean": "Response rate (%)",
                             "size": "n"})
        fig.update_traces(texttemplate="n=%{text}", textposition="outside")
        st.plotly_chart(fig, width="stretch")
    st.subheader("Apakah penerima kampanye belanja lebih banyak setelah pendapatan disamakan?")
    s = d.groupby(["Kuartil_Income", "Riwayat_Cmp"], observed=True)["Total_Belanja"].median().reset_index()
    fig = px.bar(s, x="Kuartil_Income", y="Total_Belanja", color="Riwayat_Cmp", barmode="group",
                 labels={"Total_Belanja": "Median total belanja", "Kuartil_Income": "Kuartil pendapatan", "Riwayat_Cmp": ""})
    st.plotly_chart(fig, width="stretch")
    st.info("Penerima kampanye belanja lebih tinggi di setiap kuartil pendapatan. Ini **asosiasi**, bukan bukti bahwa "
            "promosi menaikkan pembelian: pelanggan yang memang banyak belanja lebih mungkin menerima penawaran "
            "(kausalitas terbalik), dan tidak ada grup kontrol. Pembuktian membutuhkan A/B test.")

# ------------------------------------------------------------------ PLACE
with tab_place:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Kanal apa yang dipakai tiap segmen?")
        c = d.groupby("Segmen", observed=True)[list(KANAL)].sum().rename(columns=KANAL)
        c = (c.div(c.sum(axis=1), axis=0) * 100).reset_index().melt(id_vars="Segmen", var_name="Kanal", value_name="Porsi")
        fig = px.bar(c, y="Segmen", x="Porsi", color="Kanal", orientation="h", text_auto=".0f",
                     labels={"Porsi": "Porsi jumlah pembelian (%)"}, category_orders={"Segmen": SEGMEN})
        st.plotly_chart(fig, width="stretch")
    with c2:
        st.subheader("Kanal mana yang berkaitan dengan belanja tinggi?")
        kor = pd.Series({nama: d[[kol, "Total_Belanja"]].corr(method="spearman").iloc[0, 1]
                         for kol, nama in {**KANAL, "NumWebVisitsMonth": "Kunjungan web"}.items()}).reset_index()
        kor.columns = ["Kanal", "rho"]
        fig = px.bar(kor, x="Kanal", y="rho", text_auto=".2f", range_y=[-1, 1],
                     labels={"rho": "Spearman ρ dengan total belanja"})
        st.plotly_chart(fig, width="stretch")
    st.subheader("Bagaimana perilaku kunjungan web menurut pendapatan?")
    w = d.groupby("Kuartil_Income", observed=True)[["NumWebVisitsMonth", "NumWebPurchases"]].mean().reset_index().melt(
        id_vars="Kuartil_Income", var_name="Ukuran", value_name="Rata-rata")
    w["Ukuran"] = w["Ukuran"].map({"NumWebVisitsMonth": "Kunjungan web / bulan", "NumWebPurchases": "Pembelian web (2 thn)"})
    fig = px.bar(w, x="Kuartil_Income", y="Rata-rata", color="Ukuran", barmode="group",
                 labels={"Kuartil_Income": "Kuartil pendapatan"})
    st.plotly_chart(fig, width="stretch")
    st.caption("Pendapatan rendah paling sering berkunjung tetapi paling sedikit membeli lewat web. Korelasi negatif "
               "kunjungan–belanja hilang setelah dikelompokkan per kuartil pendapatan (confounder: Income).")

# ------------------------------------------------------------------ SEGMEN & TARGET
with tab_segmen:
    st.subheader("Profil segmen pelanggan (K-Means, k = 4)")
    prof = d.groupby("Segmen", observed=True).agg(
        Pelanggan=("ID", "size"), Income_median=("Income", "median"), Anak=("Anak", "mean"),
        Belanja_median=("Total_Belanja", "median"), Pembelian=("Total_Pembelian", "mean"),
        Diskon=("NumDealsPurchases", "mean"), Kunjungan_web=("NumWebVisitsMonth", "mean"),
        Response_rate=("Response", "mean"))
    prof.insert(1, "Porsi_nilai_%", d.groupby("Segmen", observed=True)["Total_Belanja"].sum() / d["Total_Belanja"].sum() * 100)
    prof["Response_rate"] *= 100
    st.dataframe(prof.round(1), width="stretch")

    st.subheader("Target kampanye: pelanggan yang pernah menerima penawaran kampanye 1–5")
    dd = d.dropna(subset=["Response"])
    m = dd["Total_Cmp"] >= 1
    if m.sum() == 0:
        st.warning("Tidak ada pelanggan target pada filter ini.")
    else:
        rr_t = dd.loc[m, "Response"].mean()
        t = st.columns(4)
        t[0].metric("Pelanggan dikontak", f"{m.sum():,}", f"{m.mean():.0%} dari pelanggan terfilter", delta_color="off")
        t[1].metric("Response rate target", f"{rr_t:.1%}", f"{(rr_t - rr) * 100:+.1f} poin vs kontak semua")
        t[2].metric("Kelipatan vs kontak semua", f"{rr_t / rr:.1f}×" if rr > 0 else "-")
        t[3].metric("Responden terjangkau", f"{dd.loc[m, 'Response'].sum() / max(dd['Response'].sum(), 1):.0%}")

# ------------------------------------------------------------------ CATATAN
with tab_catatan:
    st.markdown("""
**Definisi KPI**
- *Jumlah pelanggan* = jumlah baris setelah filter (1 baris = 1 pelanggan).
- *Total nilai belanja* = Σ MntWines + MntFruits + MntMeatProducts + MntFishProducts + MntSweetProducts + MntGoldProds (2 tahun).
- *Median belanja* dipakai karena distribusi belanja sangat menceng ke kanan.
- *Response rate* = % pelanggan dengan Response = 1 pada kampanye terakhir (1 baris dengan Response tidak diketahui dikecualikan).
- *Pernah menerima kampanye* = % pelanggan dengan minimal satu AcceptedCmp1–5 = 1.
- *Kunjungan web* = rata-rata NumWebVisitsMonth (kunjungan situs web pada bulan terakhir).

**Kolom data mentah yang tidak digunakan** (tetap tercatat di kamus data dan clean dataset):
- `Z_CostContact`: nilainya sama di semua baris (3); kolom parameter internal sistem sumber yang maknanya tidak didokumentasikan.
- `Z_Revenue`: nilainya sama di semua baris (11); kolom parameter internal sistem sumber yang maknanya tidak didokumentasikan.
- `Complain`: hanya ±1% pelanggan bernilai 1 dan tidak ada pertanyaan analitik tentang keluhan.
- `Marital_Status`: median total belanja Single, Together, Married, dan Divorced hampir sama; Widow lebih tinggi tetapi hanya ±3% pelanggan.
- `Recency`: tanggal kampanye tidak tersedia, sehingga urutan pembelian terakhir dan kampanye tidak diketahui.
- `Year_Birth`, `Dt_Customer`: tidak dibutuhkan untuk menjawab keempat pertanyaan analitik.

**Asumsi**: satu ID adalah satu pelanggan yang berbeda (metadata: ID = pengenal unik pelanggan).

**Data lineage**: marketing_campaign_peserta.csv → validasi & cleaning (Modul 4) → marketing_campaign_clean.csv →
variabel turunan + segmen K-Means (Modul 5) → output/data_analitik.csv → filter dashboard → agregasi per grafik.

**Keterbatasan**: data observasional tanpa grup kontrol dan tanpa tanggal kampanye, sehingga hubungan yang tampil adalah
asosiasi. Tidak ada data margin/harga, sehingga dampak diskon terhadap keuntungan tidak dapat dihitung. Income
diimputasi pada ±1,2% pelanggan (median per pendidikan).
""")
