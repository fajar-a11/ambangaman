"""Tema AmbangAman bergaya portal DLH DKI Jakarta."""
import base64
from pathlib import Path

import streamlit as st

_LOGO = Path(__file__).with_name("logo_ambangaman.png")


def _html(teks: str) -> None:
    # Buang indentasi supaya Markdown tidak menganggapnya blok kode
    st.markdown("".join(b.strip() + " " for b in teks.splitlines()), unsafe_allow_html=True)


def apply_theme() -> None:
    _html("""<style>
    @import url('https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&display=swap');
    html, body, .stApp, .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp label, .stApp button, .stApp input {font-family:'Instrument Sans',sans-serif !important;}
    html {scroll-behavior:smooth;}
    header[data-testid="stHeader"] {display:none;}
    .stApp {background:radial-gradient(circle at 15% 22%,#E4F7EE 0,transparent 32%),radial-gradient(circle at 55% 12%,#FFF1E2 0,transparent 30%),radial-gradient(circle at 88% 30%,#E3F4F6 0,transparent 32%),#FAFBFC;}
    .block-container {max-width:1240px;padding-top:1rem !important;}
    .nav {display:flex;align-items:center;justify-content:space-between;gap:1rem;flex-wrap:wrap;background:#fff;padding:.8rem 1.5rem;border-radius:14px;box-shadow:0 2px 14px rgba(15,23,42,.07);}
    .brand {display:flex;align-items:center;gap:.8rem;}
    .brand img {height:46px;}
    .brand b {display:block;font-size:1.3rem;line-height:1.1;color:#1C4526;}
    .brand b span {color:#2C4356;}
    .brand small {color:#F2600C;font-weight:600;font-size:.78rem;}
    .menu {display:flex;align-items:center;gap:1.8rem;}
    .menu a {color:#334155 !important;text-decoration:none !important;font-weight:500;font-size:.92rem;}
    .menu a:hover {color:#F2600C !important;}
    .menu a.cta {background:#F59A23;color:#fff !important;padding:.55rem 1.1rem;border-radius:9px;font-weight:700;}
    .hero {text-align:center;padding:2.8rem 1rem 1.8rem;}
    .hero h1 {font-size:2.3rem;font-weight:700;color:#1E293B;line-height:1.2;padding:0;margin:0 0 .7rem;}
    .hero p {max-width:660px;margin:0 auto;color:#64748B;font-size:1.02rem;}
    .services {display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;background:#fff;border-radius:18px;padding:1.8rem 1rem;margin-bottom:1.6rem;box-shadow:0 6px 24px rgba(15,23,42,.07);text-align:center;}
    .services a .icon {width:50px;height:50px;margin:0 auto .8rem;border-radius:11px;background:linear-gradient(135deg,#FF6A00,#F4500C);display:flex;align-items:center;justify-content:center;box-shadow:0 5px 12px rgba(244,80,12,.25);}
    .services h4 {font-size:.95rem;font-weight:600;color:#1E293B;margin:0;padding:0 0 .3rem;}
    .services p {font-size:.8rem;color:#7C8799;margin:0;line-height:1.45;}
    .dlh-dark-panel {background:#fff !important;border:1px solid #E8ECF1;border-top:4px solid #F2600C;box-shadow:0 4px 16px rgba(15,23,42,.05);}
    .dlh-dark-panel h4 {color:#1E293B !important;}
    .dlh-dark-panel p {color:#64748B !important;}
    .status-card {border-radius:14px;}
    div[data-testid="stPlotlyChart"], div[data-testid="stExpander"], div[data-testid="stForm"], div[data-testid="stMetric"], section[data-testid="stFileUploaderDropzone"] {background:#fff;border-radius:14px;}
    div[data-testid="stMetric"] {padding:1rem;border:1px solid #E8ECF1;}
    div.stButton > button, div.stFormSubmitButton > button {background:linear-gradient(135deg,#FF6A00,#F4500C) !important;border-radius:10px !important;}
    .dlh-footer {background:#1F2A33 !important;color:#CBD5E1 !important;border-top:4px solid #F2600C !important;}
    .dlh-footer b {color:#fff;}
    .services a {display:block;padding:.8rem .5rem;border-radius:14px;border:1px solid transparent;text-decoration:none !important;cursor:pointer;transition:border-color .15s,background .15s;}
    .services a:hover, .services a:focus-visible {background:#FFF6EF;border-color:#FDBA74;}
    .services a span {display:block;}
    .services a .judul {font-size:.95rem;font-weight:600;color:#1E293B;padding-bottom:.3rem;}
    .services a .ket {font-size:.8rem;color:#64748B;line-height:1.45;}
    .services a .aksi {font-size:.8rem;font-weight:700;color:#C2410C;padding-top:.5rem;}
    .langkah {display:flex;flex-wrap:wrap;gap:.8rem;margin-bottom:1.4rem;}
    .langkah div {flex:1;min-width:220px;background:#fff;border:1px solid #E8ECF1;border-radius:12px;padding:.8rem 1rem;color:#475569;font-size:.86rem;}
    .langkah b {display:block;color:#1E293B;font-size:.92rem;}
    @media (max-width:900px) {.services {grid-template-columns:repeat(2,1fr);} .menu a:not(.cta) {display:none;} .hero h1 {font-size:1.7rem;}}
    </style>""")


def render_dlh_navbar() -> None:
    logo = base64.b64encode(_LOGO.read_bytes()).decode() if _LOGO.exists() else ""
    _html(f"""<div class="nav" id="beranda">
    <div class="brand"><img src="data:image/png;base64,{logo}" alt="Logo AmbangAman">
    <div><b>Ambang<span>Aman</span></b><small>Dinas Lingkungan Hidup Provinsi DKI Jakarta</small></div></div>
    <div class="menu">
    <a href="#beranda" target="_self">Beranda</a>
    <a href="#peta-zonasi-operasional-tpst-bantargebang" target="_self">Peta Zona</a>
    <a href="#publikasi-data-arsip-riwayat-inspeksi-per-zona" target="_self">Publikasi Data</a>
    <a class="cta" href="#peta-zonasi-operasional-tpst-bantargebang" target="_self">Mulai Inspeksi</a>
    </div></div>""")


def render_hero_and_feature_cards() -> None:
    kartu = [
        ('<path d="M3 6h18M8 6V4h8v2M6 6l1 14h10l1-14"/>', "4 Titik Buang Aktif",
         "Zona I, II (Barat/Timur), dan V (Barat/Utara) beroperasi 24 jam."),
        ('<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>', "Zona III &amp; IV Terkunci",
         "Tutup permanen karena kapasitas penuh dan risiko longsor."),
        ('<path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7z"/><circle cx="12" cy="12" r="3"/>', "Inspeksi Visual",
         "Cek kualitas foto dan estimasi sudut kemiringan lereng."),
        ('<circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/>', "Keputusan Tegas",
         "Layak Lanjut Beroperasi atau Tutup Permanen."),
    ]
    peta = "peta-zonasi-operasional-tpst-bantargebang"
    arsip = "publikasi-data-arsip-riwayat-inspeksi-per-zona"
    tujuan = [(peta, "Lihat peta"), (peta, "Cek zona"), (peta, "Unggah foto"), (arsip, "Lihat arsip")]
    isi = "".join(
        f'<a href="#{target}" target="_self"><span class="icon"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2">{ikon}</svg></span>'
        f'<span class="judul">{judul}</span><span class="ket">{ket}</span><span class="aksi">{aksi}</span></a>'
        for (ikon, judul, ket), (target, aksi) in zip(kartu, tujuan)
    )
    _html(f"""<div class="hero"><h1>Deteksi Kemiringan Lereng<br>TPST Bantargebang</h1>
    <p>Unggah foto lereng timbunan untuk menilai kelayakan operasi tiap zona dan menjaga keselamatan petugas UPST.</p></div>
    <div class="services">{isi}</div>
    <div class="langkah">
    <div><b>1. Pilih zona</b>Tentukan zona yang mau diinspeksi.</div>
    <div><b>2. Unggah foto lereng</b>Foto tegak lurus, terang, dan utuh.</div>
    <div><b>3. Sahkan keputusan</b>Petugas memverifikasi lalu menyimpan.</div>
    </div>""")