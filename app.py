"""
Dashboard Business Intelligence - Analisis Kepribadian Pelanggan
PT Santapan Nusantara Retail (fiktif)

Jalankan lokal : streamlit run app.py
Sumber data    : data_analitik.csv (hasil notebook Analisis_Marketing_Campaign.ipynb)
"""
import html
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Dashboard Pelanggan", layout="wide", initial_sidebar_state="expanded")

DIR = Path(__file__).parent
DATA = DIR / "data_analitik.csv"
if not DATA.exists():
    DATA = DIR / "output" / "data_analitik.csv"

NAVY, NAVY_TUA, EMAS, BIRU, BIRU_MUDA = "#1C4278", "#0E2650", "#FDB714", "#3798D4", "#9CC9EE"
ABU, MERAH, TEKS, MUTED, GRID = "#7F8FA6", "#C0392B", "#1E2B45", "#5F6B80", "#E6EEF6"
FONT = "Avenir Next LT Pro, Metropolis, Segoe UI, sans-serif"

MNT = {"MntWines": "Wines", "MntMeatProducts": "Meat", "MntGoldProds": "Gold",
       "MntFishProducts": "Fish", "MntSweetProducts": "Sweet", "MntFruits": "Fruits"}
KANAL = {"NumWebPurchases": "Web", "NumCatalogPurchases": "Katalog", "NumStorePurchases": "Toko"}
CMP = {**{f"AcceptedCmp{i}": f"Cmp {i}" for i in range(1, 6)}, "Response": "Terakhir"}
SEGMEN = ["Bernilai Tinggi", "Menengah", "Sensitif Diskon", "Bernilai Rendah"]
WARNA_SEGMEN = dict(zip(SEGMEN, [NAVY, BIRU, EMAS, BIRU_MUDA]))
KUARTIL = ["Q1", "Q2", "Q3", "Q4"]
PENDIDIKAN = ["Dasar", "Sarjana", "Magister", "Doktor"]

# ====================================================================== gaya
CSS = """
:root { --navy:#1C4278; --emas:#FDB714; --latar:#EAF5FC; --teks:#1E2B45; --muted:#5F6B80; --garis:#D3E3F1; }
[data-testid="stMainMenu"], [data-testid="stAppDeployButton"], [data-testid="stDecoration"], footer { display:none !important; }
header[data-testid="stHeader"] { background:transparent; height:2.5rem; }
.stApp { background:var(--latar); font-variant-numeric:tabular-nums; }
.block-container { max-width:1340px; padding-top:1.4rem; padding-bottom:3rem; }
[data-testid="stVerticalBlock"] { gap:1.05rem; }

.d-head h1 { margin:0; padding:0; line-height:1.08; font-size:clamp(24px,2.4vw,33px); text-transform:uppercase; }
.d-head .t1 { display:block; font-weight:300; color:var(--navy); }
.d-head .t2 { display:block; font-weight:700; color:var(--emas); }
.d-head .sub { color:var(--muted); font-size:13px; margin-top:8px; }

[class*="st-key-kartu"] { background:#fff; border:1px solid var(--garis) !important; border-radius:18px !important;
  padding:20px 22px 18px 22px !important; overflow:hidden; }
[class*="st-key-sejajar"] [data-testid="stHorizontalBlock"] { align-items:stretch; }
[class*="st-key-sejajar"] [data-testid="stColumn"] > [data-testid="stVerticalBlock"] { height:100%; }
[class*="st-key-sejajar"] [data-testid="stColumn"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"] { flex:1 1 auto; }
[class*="st-key-sejajar"] [data-testid="stColumn"] [class*="st-key-kartu"] { height:100%; }

.d-pita { background:var(--navy); color:#fff; font-weight:600; font-size:15.5px; line-height:1.3; padding:9px 22px 9px 20px;
  border-radius:999px 0 0 999px; margin:0 -22px 2px 0; }
.d-ket { color:var(--muted); font-size:12.5px; margin:6px 0 0 2px; line-height:1.5; }
.d-catat { font-size:12.5px; color:var(--muted); line-height:1.6; border-top:1px solid var(--garis); padding-top:10px; }
.d-catat b { color:var(--navy); display:block; }

.d-band { background:var(--navy); color:#fff; border-radius:20px; padding:20px 24px 18px; box-shadow:0 6px 18px rgba(14,38,80,.16); }
.d-band .bj { display:flex; justify-content:space-between; align-items:baseline; gap:12px; flex-wrap:wrap;
  border-bottom:1px solid rgba(255,255,255,.18); padding-bottom:12px; margin-bottom:16px; }
.d-band .bj .t { font-size:17px; font-weight:700; }
.d-band .bj .s { font-size:12px; color:#BFD3EE; }
.d-band .isi { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr)); row-gap:16px; }
.d-band .it { padding:2px 16px; border-left:1px solid rgba(255,255,255,.16); }
.d-band .it:first-child { border-left:0; padding-left:2px; }
.d-band .lab { font-size:12.5px; font-weight:600; line-height:1.35; min-height:34px; }
.d-band .angka { font-size:clamp(22px,1.9vw,28px); font-weight:700; line-height:1.1; margin-top:6px; }
.d-band .it.utama .angka { color:var(--emas); }
.d-band .sat { font-size:12px; color:#BFD3EE; margin-top:4px; line-height:1.4; }

.d-wrap { overflow-x:auto; }
table.d-tbl { width:100%; border-collapse:collapse; font-size:13px; color:var(--teks); }
table.d-tbl th { font-size:11.5px; font-weight:700; color:var(--navy); text-transform:uppercase; text-align:right; padding:9px 10px;
  border:0; border-top:1px solid #00AEEF; border-bottom:2px solid var(--navy); }
table.d-tbl td { padding:8px 10px; border:0; border-bottom:1px solid #E6EEF6; text-align:right; line-height:1.4; }
table.d-tbl th:first-child, table.d-tbl td:first-child { text-align:left; white-space:nowrap; }
table.d-tbl tr:hover td { background:#F6FAFE; }
table.d-tbl.teks th, table.d-tbl.teks td { text-align:left; vertical-align:top; }
table.d-tbl td.sorot { background:#FFF8E8; font-weight:600; }
table.d-tbl th.sorot { background:var(--navy); color:#fff; }

[data-testid="stSidebar"] { background:#102A57 !important; border-right:0; }
.d-merek .t { color:#fff; font-weight:700; font-size:17px; line-height:1.25; }
.d-merek .s { color:#BFD3EE; font-size:11.5px; margin-top:3px; }
.d-lab { color:#9DB3D3; font-size:12px; font-weight:600; margin:8px 0 -6px 2px; }
[data-testid="stSidebar"] [data-testid="stPageLink"] a { border-radius:0 999px 999px 0; padding:5px 10px; }
[data-testid="stSidebar"] [data-testid="stPageLink"] a:hover { background:rgba(255,255,255,.07); }
[data-testid="stSidebar"] hr { border-color:rgba(255,255,255,.15); margin:.4rem 0; }

.d-kaki { display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap; margin-top:14px; padding-top:10px;
  border-top:1px solid var(--garis); font-size:11.5px; color:var(--muted); }
.d-kaki b { color:var(--navy); }
@media (max-width:640px) { .d-band .it { border-left:0; border-top:1px solid rgba(255,255,255,.16); padding:12px 2px 0; } }
"""
st.html(f"<style>{CSS}</style>")


def esc(x):
    return html.escape(str(x))


def angka(v, d=0):
    return f"{v:,.{d}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def persen(v, d=1):
    return angka(v * 100, d) + "%"


def rho(data, a, b):
    """Korelasi Spearman = korelasi Pearson atas peringkat (tidak memerlukan scipy)."""
    if len(data) < 3 or data[a].nunique() < 2 or data[b].nunique() < 2:
        return np.nan
    return data[a].rank().corr(data[b].rank())


def teks_rho(v):
    return "-" if pd.isna(v) else angka(v, 2)


def kepala(baris1, baris2, sub):
    st.html(f'<div class="d-head"><h1><span class="t1">{esc(baris1)}</span><span class="t2">{esc(baris2)}</span></h1>'
            f'<div class="sub">{esc(sub)}</div></div>')


def kartu(key):
    return st.container(border=True, key=f"kartu_{key}")


def sejajar(key, spec=2):
    with st.container(key=f"sejajar_{key}"):
        return st.columns(spec, gap="medium")


def judul(teks, ket=None):
    k = f'<div class="d-ket">{esc(ket)}</div>' if ket else ""
    st.html(f'<div class="d-pita">{esc(teks)}</div>{k}')


def catatan(teks, judul_catatan="Keterangan"):
    st.html(f'<div class="d-catat"><b>{esc(judul_catatan)}</b>{esc(teks)}</div>')


def panel(judul_panel, ket, items):
    isi = "".join(
        f'<div class="it{" utama" if utama else ""}"><div class="lab">{esc(l)}</div><div class="angka">{esc(n)}</div>'
        f'<div class="sat">{esc(s)}</div></div>' for l, n, s, utama in items)
    st.html(f'<div class="d-band"><div class="bj"><div class="t">{esc(judul_panel)}</div><div class="s">{esc(ket)}</div></div>'
            f'<div class="isi">{isi}</div></div>')


def tabel(kolom, baris, sorot=None, teks=False):
    th = "".join(f'<th class="{"sorot" if i == sorot else ""}">{esc(c)}</th>' for i, c in enumerate(kolom))
    tr = "".join("<tr>" + "".join(f'<td class="{"sorot" if i == sorot else ""}">{esc(v)}</td>' for i, v in enumerate(r)) + "</tr>"
                 for r in baris)
    st.html(f'<div class="d-wrap"><table class="d-tbl{" teks" if teks else ""}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>')


def grafik(fig, tinggi=330, **atur):
    sumbu = dict(automargin=True, zeroline=False, ticks="", title_font=dict(color=MUTED, size=11.5))
    fig.update_layout(
        height=tinggi, margin=dict(l=8, r=8, t=36, b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color=TEKS), separators=",.", bargap=0.36,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="center", x=0.5, title_text="", font=dict(color=NAVY, size=11.5),
                    traceorder="normal"),
        hoverlabel=dict(bgcolor=NAVY, bordercolor=NAVY, font=dict(color="#fff", family=FONT)))
    fig.update_xaxes(showgrid=False, showline=True, linecolor="#9DB6D3", tickfont=dict(color=NAVY, size=11.5), **sumbu)
    fig.update_yaxes(showgrid=True, gridcolor=GRID, griddash="dot", tickfont=dict(color=MUTED, size=10.5), **sumbu)
    if atur:
        fig.update_layout(**atur)
    st.plotly_chart(fig, width="stretch", theme=None, config={"displaylogo": False, "displayModeBar": False})


def batang(x, y, nama=None, warna=NAVY, fmt=",.0f", **kw):
    return go.Bar(x=x, y=y, name=nama, marker_color=warna, texttemplate="%{y:" + fmt + "}", textposition="outside",
                  textfont=dict(color=NAVY, size=11), cliponaxis=False, hovertemplate="%{x}: %{y:" + fmt + "}<extra></extra>", **kw)


def tumpuk(tab, warna, terang=()):
    """Batang mendatar 100%: baris = segmen, kolom = kategori."""
    fig = go.Figure()
    for kol, w in zip(tab.columns, warna):
        fig.add_bar(y=tab.index, x=tab[kol], name=kol, orientation="h", marker_color=w,
                    text=[f"{v:.0f}" if v >= 6 else "" for v in tab[kol]], textposition="inside", insidetextanchor="middle",
                    textfont=dict(color=TEKS if w in terang else "#fff", size=11),
                    hovertemplate="%{y}<br>" + kol + ": %{x:.1f}%<extra></extra>")
    fig.update_layout(barmode="stack")
    fig.update_yaxes(autorange="reversed")
    return fig


# ====================================================================== data
@st.cache_data
def muat_data(path):
    d = pd.read_csv(path)
    d["Riwayat"] = np.where(d["Pernah_Terima_Cmp"] == 1, "Pernah menerima", "Belum pernah")
    return d


if not DATA.exists():
    st.error("File data_analitik.csv tidak ditemukan. Letakkan file tersebut di folder yang sama dengan app.py.")
    st.stop()
df = muat_data(str(DATA))


def per_segmen(data, kolom):
    return data.groupby("Segmen")[kolom].sum().reindex([s for s in SEGMEN if s in set(data["Segmen"])])


def porsi(tab):
    return tab.div(tab.sum(axis=1), axis=0) * 100


# ====================================================================== halaman
def hal_ringkasan():
    kepala("Ringkasan", "Pelanggan", "Gambaran umum kelompok People, Product, Promotion, dan Place sesuai filter")
    rr = d["Response"].mean()
    panel("Angka utama", f"{angka(len(d))} dari {angka(len(df))} pelanggan terpilih", [
        ("Jumlah pelanggan", angka(len(d)), persen(len(d) / len(df)) + " dari total", False),
        ("Total nilai belanja", angka(d["Total_Belanja"].sum()), "dalam 2 tahun", False),
        ("Median belanja", angka(d["Total_Belanja"].median()), "per pelanggan", False),
        ("Response rate", persen(rr), "kampanye terakhir", True),
        ("Pernah menerima kampanye", persen(d["Pernah_Terima_Cmp"].mean()), "kampanye 1 sampai 5", False),
        ("Kunjungan web", angka(d["NumWebVisitsMonth"].mean(), 1), "rata-rata per bulan", False)])

    g = d.groupby("Segmen").agg(n=("ID", "size"), nilai=("Total_Belanja", "sum"), med=("Total_Belanja", "median"),
                                rr=("Response", "mean")).reindex([s for s in SEGMEN if s in set(d["Segmen"])])
    a, b = sejajar("ringkas", [1.1, 1])
    with a, kartu("porsi"):
        judul("Porsi pelanggan dan porsi nilai belanja", "Dalam persen, per segmen")
        fig = go.Figure([batang(g.index, g["n"] / g["n"].sum() * 100, "Porsi pelanggan", BIRU_MUDA, ".1f"),
                         batang(g.index, g["nilai"] / g["nilai"].sum() * 100, "Porsi nilai belanja", NAVY, ".1f")])
        grafik(fig, 340, barmode="group")
    with b, kartu("tabel_segmen"):
        judul("Ikhtisar segmen", "Empat segmen hasil K-Means")
        tabel(["Segmen", "Pelanggan", "Median belanja", "Response rate"],
              [[s, angka(r["n"]), angka(r["med"]), persen(r["rr"])] for s, r in g.iterrows()], sorot=3)
        catatan("Segmen dibentuk dari pendapatan, jumlah anak, nilai belanja, frekuensi pembelian, pemakaian diskon, "
                "dan kunjungan web. Respons kampanye tidak dipakai sebagai fitur.")


def hal_people():
    kepala("People", "Profil Pelanggan", "Profil seperti apa yang memberikan nilai belanja terbesar")
    a, b = sejajar("people")
    with a, kartu("p_bar"):
        judul("Median belanja menurut pendapatan dan jumlah anak", "Q1 pendapatan terendah, Q4 tertinggi")
        g = d.assign(A=d["Anak"].clip(upper=2)).pivot_table(index="Kuartil_Income", columns="A", values="Total_Belanja",
                                                            aggfunc="median").reindex(KUARTIL)
        label = {0: "Tanpa anak", 1: "1 anak", 2: "2 anak atau lebih"}
        fig = go.Figure([go.Bar(x=g.index, y=g[k], name=label[k], marker_color=w,
                                hovertemplate="%{x}: %{y:,.0f}<extra>" + label[k] + "</extra>")
                         for k, w in zip(g.columns, [NAVY, BIRU, BIRU_MUDA])])
        grafik(fig, 360, barmode="group")
        catatan("Pada kelompok pendapatan yang sama, belanja dapat dibandingkan menurut jumlah anak.")
    with b, kartu("p_scatter"):
        judul("Pendapatan dan total belanja", "Satu titik mewakili satu pelanggan")
        fig = go.Figure()
        for s in SEGMEN:
            x = d[d["Segmen"] == s]
            fig.add_scatter(x=x["Income"], y=x["Total_Belanja"], mode="markers", name=s,
                            marker=dict(color=WARNA_SEGMEN[s], size=6, opacity=.65),
                            hovertemplate="Income %{x:,.0f}<br>Belanja %{y:,.0f}<extra>" + s + "</extra>")
        fig.update_xaxes(title_text="Income")
        fig.update_yaxes(title_text="Total belanja")
        grafik(fig, 360)
        catatan(f"Korelasi Spearman pendapatan dengan total belanja pada filter ini: {teks_rho(rho(d, 'Income', 'Total_Belanja'))}. "
                "Ini asosiasi, bukan bukti sebab-akibat.")


def hal_product():
    kepala("Product", "Kategori Produk", "Kategori produk yang dominan pada tiap segmen pelanggan")
    with kartu("prod_segmen"):
        judul("Komposisi nilai belanja per segmen", "Dalam persen dari nilai belanja segmen")
        tab = porsi(per_segmen(d, list(MNT)).rename(columns=MNT))
        grafik(tumpuk(tab, [NAVY, BIRU, EMAS, BIRU_MUDA, ABU, "#C9D6E8"], (EMAS, BIRU_MUDA, "#C9D6E8")), 320)
    a, b = sejajar("produk")
    with a, kartu("prod_total"):
        judul("Nilai belanja per kategori", "Total 2 tahun")
        t = d[list(MNT)].sum().rename(MNT).sort_values(ascending=False)
        fig = go.Figure(batang(t.index, t.values))
        fig.update_yaxes(showticklabels=False, showgrid=False)
        grafik(fig, 320)
    with b, kartu("prod_tabel"):
        judul("Porsi kategori per segmen", "Dalam persen")
        tabel(["Segmen"] + list(tab.columns), [[s] + [angka(v, 1) for v in r] for s, r in tab.iterrows()])
        catatan("Wines dan Meat merupakan kategori dengan nilai terbesar. Komposisi berbeda antarsegmen.")


def hal_promotion():
    kepala("Promotion", "Kampanye dan Diskon", "Siapa yang responsif terhadap kampanye dan apa kaitannya dengan belanja")
    a, b = sejajar("promo1")
    with a, kartu("pr_segmen"):
        judul("Penerimaan kampanye per segmen", "Persentase pelanggan yang menerima")
        t = d.groupby("Segmen")[list(CMP)].mean() * 100
        fig = go.Figure([go.Bar(x=list(CMP.values()), y=t.loc[s], name=s, marker_color=WARNA_SEGMEN[s],
                                hovertemplate="%{x}: %{y:.1f}%<extra>" + s + "</extra>") for s in SEGMEN if s in t.index])
        grafik(fig, 340, barmode="group")
    with b, kartu("pr_kuartil"):
        judul("Penerimaan kampanye per kuartil pendapatan", "Persentase pelanggan yang menerima")
        t = d.groupby("Kuartil_Income")[list(CMP)].mean() * 100
        fig = go.Figure([go.Bar(x=list(CMP.values()), y=t.loc[q], name=q, marker_color=w,
                                hovertemplate="%{x}: %{y:.1f}%<extra>" + q + "</extra>")
                         for q, w in zip(KUARTIL, ["#C9D6E8", BIRU_MUDA, BIRU, NAVY]) if q in t.index])
        grafik(fig, 340, barmode="group")
    a, b = sejajar("promo2")
    with a, kartu("pr_belanja"):
        judul("Belanja menurut riwayat kampanye", "Median total belanja pada pendapatan yang setara")
        t = d.pivot_table(index="Kuartil_Income", columns="Riwayat", values="Total_Belanja", aggfunc="median").reindex(KUARTIL)
        fig = go.Figure([batang(t.index, t[k], k, w) for k, w in (("Belum pernah", BIRU_MUDA), ("Pernah menerima", NAVY)) if k in t])
        grafik(fig, 340, barmode="group")
        catatan("Hubungan ini belum kausal: pelanggan yang banyak belanja mungkin lebih mau menerima tawaran, "
                "dan tidak ada kelompok kontrol. Pembuktian memerlukan A/B test.")
    with b, kartu("pr_diskon"):
        judul("Porsi pembelian dengan diskon", "Median, menurut kuartil pendapatan")
        t = (d.groupby("Kuartil_Income")["Porsi_Diskon"].median() * 100).reindex(KUARTIL)
        fig = go.Figure(batang(t.index, t.values, fmt=".0f"))
        fig.update_yaxes(title_text="Persen")
        grafik(fig, 340, showlegend=False)
        catatan(f"Korelasi Spearman pendapatan dengan porsi diskon pada filter ini: {teks_rho(rho(d, 'Income', 'Porsi_Diskon'))}.")


def hal_place():
    kepala("Place", "Kanal Pembelian", "Kanal yang berkaitan dengan belanja tinggi dan perilaku kunjungan situs web")
    a, b = sejajar("place1")
    with a, kartu("pl_segmen"):
        judul("Komposisi kanal per segmen", "Dalam persen dari jumlah pembelian")
        grafik(tumpuk(porsi(per_segmen(d, list(KANAL)).rename(columns=KANAL)), [BIRU_MUDA, NAVY, EMAS], (BIRU_MUDA, EMAS)), 320)
    with b, kartu("pl_kor"):
        judul("Hubungan kanal dengan total belanja", "Korelasi Spearman")
        kolom = {"NumCatalogPurchases": "Katalog", "NumStorePurchases": "Toko", "NumWebPurchases": "Web",
                 "NumWebVisitsMonth": "Kunjungan web"}
        v = [rho(d, k, "Total_Belanja") for k in kolom]
        fig = go.Figure(batang(list(kolom.values()), v, fmt=".2f"))
        fig.update_traces(marker_color=[MERAH if x < 0 else NAVY for x in v])
        grafik(fig, 320, showlegend=False, yaxis_range=[-1, 1.1])
    a, b = sejajar("place2")
    with a, kartu("pl_web_q"):
        judul("Kunjungan web dan belanja per kuartil pendapatan", "Korelasi Spearman di dalam tiap kuartil")
        v = [rho(d[d["Kuartil_Income"] == q], "NumWebVisitsMonth", "Total_Belanja") for q in KUARTIL]
        fig = go.Figure(batang(KUARTIL, v, fmt=".2f"))
        fig.update_traces(marker_color=[MERAH if x < 0 else NAVY for x in v])
        grafik(fig, 320, showlegend=False, yaxis_range=[-1, 1])
        catatan(f"Secara keseluruhan korelasinya {teks_rho(rho(d, 'NumWebVisitsMonth', 'Total_Belanja'))}. Nilai per kuartil "
                "menunjukkan hubungan setelah pendapatan disamakan.")
    with b, kartu("pl_web"):
        judul("Kunjungan dan pembelian web", "Rata-rata per pelanggan, menurut kuartil pendapatan")
        w = d.groupby("Kuartil_Income")[["NumWebVisitsMonth", "NumWebPurchases"]].mean().reindex(KUARTIL)
        fig = go.Figure([batang(w.index, w["NumWebVisitsMonth"], "Kunjungan per bulan", BIRU_MUDA, ".1f"),
                         batang(w.index, w["NumWebPurchases"], "Pembelian web (2 tahun)", NAVY, ".1f")])
        grafik(fig, 320, barmode="group")


def hal_segmen():
    kepala("Segmen", "dan Target", "Profil segmen dan hasil aturan target kampanye")
    with kartu("profil"):
        judul("Profil segmen pelanggan", "K-Means, empat segmen")
        g = d.groupby("Segmen").agg(n=("ID", "size"), inc=("Income", "median"), anak=("Anak", "mean"),
                                    bel=("Total_Belanja", "median"), beli=("Total_Pembelian", "mean"),
                                    diskon=("NumDealsPurchases", "mean"), web=("NumWebVisitsMonth", "mean"),
                                    rr=("Response", "mean")).reindex([s for s in SEGMEN if s in set(d["Segmen"])])
        nilai = d.groupby("Segmen")["Total_Belanja"].sum() / d["Total_Belanja"].sum()
        tabel(["Segmen", "Pelanggan", "Porsi nilai", "Median pendapatan", "Rata-rata anak", "Median belanja",
               "Total pembelian", "Pembelian diskon", "Kunjungan web", "Response rate"],
              [[s, angka(r["n"]), persen(nilai[s]), angka(r["inc"]), angka(r["anak"], 1), angka(r["bel"]), angka(r["beli"], 1),
                angka(r["diskon"], 1), angka(r["web"], 1), persen(r["rr"])] for s, r in g.iterrows()], sorot=9)

    dd = d.dropna(subset=["Response"])
    m = dd["Total_Cmp"] >= 1
    if m.sum() == 0:
        catatan("Tidak ada pelanggan target pada filter ini.")
        return
    rr, rr_t = dd["Response"].mean(), dd.loc[m, "Response"].mean()
    jangkau = dd.loc[m, "Response"].sum() / max(dd["Response"].sum(), 1)
    panel("Aturan target: pelanggan yang pernah menerima penawaran kampanye 1 sampai 5", "Dibandingkan dengan menghubungi semua", [
        ("Pelanggan dihubungi", angka(m.sum()), persen(m.mean()) + " dari pelanggan terpilih", False),
        ("Response rate target", persen(rr_t), f"semua pelanggan {persen(rr)}", True),
        ("Kelipatan", (angka(rr_t / rr, 1) + " kali") if rr > 0 else "-", "dibanding menghubungi semua", False),
        ("Responden terjangkau", persen(jangkau), "dari seluruh responden", False)])
    with kartu("banding"):
        judul("Perbandingan kampanye massal dan aturan target", "Berdasarkan respons kampanye terakhir")
        tabel(["Ukuran", "Kampanye massal", "Aturan target"],
              [["Jumlah pelanggan dihubungi", angka(len(dd)), angka(m.sum())],
               ["Porsi basis pelanggan", "100,0%", persen(m.mean())],
               ["Response rate", persen(rr), persen(rr_t)],
               ["Responden terjangkau", "100,0%", persen(jangkau)]], sorot=2)
        catatan("Hasil aturan target merupakan estimasi dari kampanye sebelumnya dan perlu diuji pada kampanye berikutnya.")


# Rekomendasi disusun dari seluruh pelanggan (bukan hasil filter). Angka target adalah usulan.
REKOMENDASI_UMUM = [
    ["Ganti kampanye massal dengan kampanye kepada pelanggan yang pernah menerima penawaran kampanye 1 sampai 5.",
     "Response rate aturan ini jauh di atas kampanye massal, dengan kontak yang jauh lebih sedikit.",
     "Response rate minimal 30% dan menjangkau minimal 50% responden."],
    ["Jalankan kampanye berikutnya sebagai A/B test: sisihkan secara acak 15% pelanggan target sebagai kelompok kontrol.",
     "Belanja penerima kampanye lebih besar, tetapi sebab-akibatnya belum terbukti.",
     "Selisih belanja 3 bulan antarkelompok diuji pada taraf signifikansi 5%."],
    ["Lengkapi pencatatan data: tanggal dan biaya tiap kampanye, harga dan margin, serta validasi saat input.",
     "Tanpa data ini dampak kampanye dan keuntungan tidak dapat dihitung, dan ada isian yang tidak wajar.",
     "Tanggal dan biaya tercatat pada setiap kampanye berikutnya."],
]
REKOMENDASI_SEGMEN = {
    "Bernilai Tinggi": (
        "Pertahankan: program loyalitas dan bundling Wines serta Meat lewat katalog dan toko, tanpa diskon besar.",
        "Penyumbang belanja terbesar dan paling responsif. Porsi pembelian diskonnya paling kecil.",
        "Minimal 90% tetap berbelanja dan median belanja naik 10% dalam 6 bulan.",
        "Pelanggan aktif dan median belanja, dibanding 6 bulan sebelumnya."),
    "Menengah": (
        "Kembangkan: paket Wines di toko dan web; kontak berbayar diprioritaskan ke yang pernah menerima penawaran.",
        "Penyumbang belanja kedua dengan porsi Wines terbesar, tetapi respons kampanyenya rendah.",
        "Response rate segmen minimal 20% dan median belanja naik 5% dalam 6 bulan.",
        "Response rate kampanye berikutnya dan median belanja."),
    "Sensitif Diskon": (
        "Kendalikan diskon: batasi besaran diskon dan uji penawaran paket keluarga lewat web.",
        "Anak paling banyak, paling sering memakai diskon dan web, respons di atas rata-rata.",
        "Porsi pembelian diskon turun dari median 45% menjadi maksimal 35% tanpa penurunan median belanja (6 bulan).",
        "Porsi pembelian diskon dan median belanja."),
    "Bernilai Rendah": (
        "Hemat biaya: hentikan kontak berbayar, kecuali yang pernah menerima penawaran; selebihnya email atau web.",
        "Jumlah pelanggan terbanyak, tetapi nilai belanja dan respons paling kecil.",
        "Rata-rata pembelian web naik 20% dalam 6 bulan.",
        "Jumlah pembelian web, dibanding 6 bulan sebelumnya."),
}


def hal_rekomendasi():
    kepala("Rekomendasi", "Strategi Pemasaran", "Rekomendasi umum dan rekomendasi khusus tiap segmen")
    dr = df.dropna(subset=["Response"])
    m = dr["Total_Cmp"] >= 1
    panel("Dasar rekomendasi umum", "Dihitung dari seluruh pelanggan", [
        ("Response rate kampanye massal", persen(dr["Response"].mean()), f"{angka(len(dr))} pelanggan dihubungi", False),
        ("Response rate aturan target", persen(dr.loc[m, "Response"].mean()), f"{angka(m.sum())} pelanggan dihubungi", True),
        ("Kontak berkurang", persen(1 - m.mean()), "dibanding kampanye massal", False),
        ("Responden terjangkau", persen(dr.loc[m, "Response"].sum() / dr["Response"].sum()), "dari seluruh responden", False)])
    with kartu("rek_umum"):
        judul("Rekomendasi umum", "Berlaku untuk seluruh pelanggan")
        tabel(["No", "Rekomendasi", "Alasan dari data", "Target (usulan)"],
              [[str(i + 1)] + r for i, r in enumerate(REKOMENDASI_UMUM)], teks=True)

    pilih = [s for s in SEGMEN if s in set(d["Segmen"])]
    total = df["Total_Belanja"].sum()
    for i in range(0, len(pilih), 2):
        kolom = sejajar(f"rek{i}")
        for wadah, s in zip(kolom, pilih[i:i + 2]):
            x = df[df["Segmen"] == s]
            xr = x.dropna(subset=["Response"])
            tindakan, alasan, target, ukur = REKOMENDASI_SEGMEN[s]
            pernah = xr["Total_Cmp"] >= 1
            with wadah, kartu(f"rek_seg_{SEGMEN.index(s)}"):
                judul(f"Segmen {s}",
                      f"{angka(len(x))} pelanggan ({persen(len(x) / len(df))}), {persen(x['Total_Belanja'].sum() / total)} nilai belanja")
                tabel(["Uraian", "Isi"], [
                    ["Tindakan", tindakan],
                    ["Alasan", alasan],
                    ["Angka dasar", f"Median belanja {angka(x['Total_Belanja'].median())}; response rate {persen(xr['Response'].mean())}; "
                                    f"pernah menerima penawaran {angka(pernah.sum())} pelanggan "
                                    f"(response rate {persen(xr.loc[pernah, 'Response'].mean())})"],
                    ["Target (usulan)", target],
                    ["Cara mengukur", ukur]], teks=True)
    catatan("Angka target adalah usulan yang perlu disepakati manajemen dan diuji pada kampanye berikutnya. "
            "Filter Segmen menentukan kartu segmen yang ditampilkan.")


def hal_catatan():
    kepala("Catatan", "Definisi dan Keterbatasan", "Definisi KPI, asal data, dan batas kesimpulan")
    a, b = sejajar("catat1")
    with a, kartu("def"):
        judul("Definisi KPI")
        tabel(["KPI", "Definisi"], [
            ["Jumlah pelanggan", "Jumlah baris setelah filter; satu baris satu pelanggan"],
            ["Total nilai belanja", "Jumlah belanja enam kategori produk dalam 2 tahun"],
            ["Median belanja", "Dipakai karena distribusi belanja menceng ke kanan"],
            ["Response rate", "Persentase pelanggan dengan Response = 1"],
            ["Pernah menerima kampanye", "Minimal satu AcceptedCmp1 sampai AcceptedCmp5"],
            ["Kunjungan web", "Rata-rata kunjungan situs web pada bulan terakhir"]], teks=True)
    with b, kartu("tidak"):
        judul("Kolom yang tidak dipakai")
        tabel(["Kolom", "Alasan"], [
            ["Z_CostContact, Z_Revenue", "Nilai sama di semua baris"],
            ["Recency", "Tanggal kampanye tidak tersedia"],
            ["Marital_Status", "Median belanja status utama hampir sama"],
            ["Complain", "Hanya sekitar 1% bernilai 1"],
            ["Year_Birth, Dt_Customer", "Tidak dibutuhkan untuk empat pertanyaan analitik"]], teks=True)
    with kartu("batas"):
        judul("Alur data dan keterbatasan")
        catatan("Alur: marketing_campaign_peserta.csv, validasi dan pembersihan, clean dataset, variabel turunan dan segmentasi, "
                "data_analitik.csv, filter dashboard, grafik.", "Alur data")
        catatan("Data observasional tanpa kelompok kontrol dan tanpa tanggal kampanye, sehingga seluruh hubungan adalah asosiasi. "
                "Data harga dan margin tidak tersedia. Sebagian pendapatan merupakan hasil imputasi. Satu ID dianggap satu pelanggan.", "Keterbatasan")


# ====================================================================== navigasi dan filter
HALAMAN = [st.Page(hal_ringkasan, title="Ringkasan", default=True),
           st.Page(hal_people, title="People", url_path="people"),
           st.Page(hal_product, title="Product", url_path="product"),
           st.Page(hal_promotion, title="Promotion", url_path="promotion"),
           st.Page(hal_place, title="Place", url_path="place"),
           st.Page(hal_segmen, title="Segmen dan target", url_path="segmen"),
           st.Page(hal_rekomendasi, title="Rekomendasi", url_path="rekomendasi"),
           st.Page(hal_catatan, title="Catatan", url_path="catatan")]
pg = st.navigation(HALAMAN, position="hidden")

with st.sidebar:
    st.html('<div class="d-merek"><div class="t">Analisis Pelanggan</div>'
            '<div class="s">PT Santapan Nusantara Retail (fiktif)</div></div>')
    st.html('<div class="d-lab">Halaman</div>')
    for h in HALAMAN:
        st.page_link(h, width="stretch")
    st.divider()
    st.html('<div class="d-lab">Filter</div>')
    f_segmen = st.multiselect("Segmen", SEGMEN, key="f_segmen", placeholder="Semua segmen")
    f_pend = st.multiselect("Pendidikan", PENDIDIKAN, key="f_pend", placeholder="Semua pendidikan")
    f_anak = st.multiselect("Jumlah anak di rumah", sorted(df["Anak"].unique().tolist()), key="f_anak", placeholder="Semua")
    lo, hi = int(df["Income"].min()), int(np.ceil(df["Income"].max()))
    f_income = st.slider("Rentang Income", lo, hi, (lo, hi), step=1, key="f_income")

aktif = pg.url_path
st.html("<style>" + f"[data-testid='stSidebar'] [data-testid='stPageLink'] a[href$='/{aktif}']"
        "{background:rgba(255,255,255,.17) !important;}</style>")

d = df[df["Income"].between(*f_income)]
for kolom, pilih in (("Segmen", f_segmen), ("Pendidikan", f_pend), ("Anak", f_anak)):
    if pilih:
        d = d[d[kolom].isin(pilih)]

if d.empty:
    st.warning("Tidak ada pelanggan untuk kombinasi filter ini. Longgarkan filter di sidebar.")
    st.stop()

pg.run()
st.html('<div class="d-kaki"><span>Dashboard Business Intelligence | PT Santapan Nusantara Retail (fiktif)</span>'
        f'<span><b>{angka(len(d))}</b> pelanggan ditampilkan</span></div>')
