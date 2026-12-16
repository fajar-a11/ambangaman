"""Dashboard Web AmbangAman — Sistem Deteksi Kemiringan Lereng TPST Bantargebang (UPST DLH DKI Jakarta)."""

import sys
from pathlib import Path
import time
import streamlit as st
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.config import (
    CONFIDENCE_THRESHOLD,
    SLOPE_THRESHOLD_DEG,
    STATUS_LAYAK,
    STATUS_TUTUP,
    ZONES,
)
from src.decision_engine import DecisionResult, evaluate_zone_decision
from src.inference import SlopeInferenceModel
from src.map_view import build_zoning_map
from src.preprocessing import run_preprocessing_pipeline
from src.storage import load_inspection_history, save_verified_inspection

st.set_page_config(
    page_title="AmbangAman — DLH Provinsi DKI Jakarta | TPST Bantargebang",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Desain UI/UX mengadaptasi portal resmi Dinas Lingkungan Hidup Provinsi DKI Jakarta & identitas AmbangAman
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #1E293B;
    }

    .stApp {
        background-color: #FFFFFF;
    }

    /* Hilangkan padding atas berlebih bawaan Streamlit */
    .block-container {
        padding-top: 1.2rem !important;
        padding-bottom: 2.5rem !important;
        max-width: 1280px;
    }

    /* Navbar ala portal resmi DLH Provinsi DKI Jakarta */
    .dlh-navbar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: #FFFFFF;
        border-bottom: 1px solid #E2E8F0;
        padding: 0.75rem 1.25rem;
        margin-bottom: 1.25rem;
        border-radius: 12px;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
        flex-wrap: wrap;
        gap: 1rem;
    }

    .dlh-brand-group {
        display: flex;
        align-items: center;
        gap: 0.85rem;
    }

    .dlh-divider-v {
        width: 1.5px;
        height: 34px;
        background-color: #CBD5E1;
    }

    .dlh-title-block {
        line-height: 1.2;
    }

    .dlh-instansi {
        font-size: 0.98rem;
        font-weight: 800;
        color: #1E293B;
        margin: 0;
    }

    .dlh-provinsi {
        font-size: 0.78rem;
        font-weight: 600;
        color: #F36F21;
        margin: 0;
    }

    .ambang-wordmark {
        font-size: 1.15rem;
        font-weight: 800;
        letter-spacing: -0.02em;
    }

    .ambang-green { color: #1C4526; }
    .ambang-navy { color: #21384A; }

    .dlh-nav-links {
        display: flex;
        align-items: center;
        gap: 1.35rem;
        font-size: 0.86rem;
        font-weight: 600;
        color: #475569;
    }

    .dlh-nav-active {
        color: #F36F21;
        font-weight: 700;
        border-bottom: 2px solid #F36F21;
        padding-bottom: 2px;
    }

    .dlh-pill-btn {
        background: linear-gradient(135deg, #F36F21 0%, #E05A10 100%);
        color: #FFFFFF !important;
        padding: 0.48rem 1.05rem;
        border-radius: 8px;
        font-size: 0.82rem;
        font-weight: 700;
        box-shadow: 0 3px 8px rgba(243, 111, 33, 0.28);
    }

    /* Hero Section Portal */
    .hero-banner {
        background: linear-gradient(180deg, #FFFFFF 0%, #F4F7FA 100%);
        border: 1px solid #E2E8F0;
        border-radius: 16px;
        padding: 1.5rem 1.75rem;
        margin-bottom: 1.25rem;
    }

    .breadcrumb-text {
        font-size: 0.78rem;
        color: #64748B;
        font-weight: 600;
        margin-bottom: 0.45rem;
    }

    .breadcrumb-text span {
        color: #F36F21;
    }

    .hero-main-title {
        font-size: 1.65rem;
        font-weight: 800;
        color: #1E293B;
        margin: 0 0 0.35rem 0;
        line-height: 1.25;
    }

    .hero-subtitle {
        font-size: 0.93rem;
        color: #475569;
        margin: 0;
        max-width: 860px;
    }

    /* 4 Kartu Layanan Ikon Oranye khas DLH DKI Jakarta */
    .dlh-service-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1rem;
        margin-bottom: 1.5rem;
    }

    @media (max-width: 992px) {
        .dlh-service-grid { grid-template-columns: repeat(2, 1fr); }
        .dlh-nav-links { display: none; }
    }

    .dlh-service-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 1.15rem 1rem;
        text-align: center;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }

    .dlh-service-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 18px rgba(15, 23, 42, 0.07);
        border-color: #FDBA74;
    }

    .dlh-orange-icon {
        width: 46px;
        height: 46px;
        background-color: #F36F21;
        border-radius: 11px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        margin-bottom: 0.65rem;
        box-shadow: 0 4px 10px rgba(243, 111, 33, 0.25);
    }

    .dlh-card-title {
        font-size: 0.92rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 0.25rem;
    }

    .dlh-card-desc {
        font-size: 0.78rem;
        color: #64748B;
        line-height: 1.4;
    }

    /* Kartu Panel Inspeksi Dark Slate (inspirasi kartu informasi bawah DLH) */
    .dlh-dark-panel {
        background: linear-gradient(145deg, #23272A 0%, #1B242C 100%);
        color: #FFFFFF;
        border-radius: 14px;
        padding: 1.25rem 1.35rem;
        margin-bottom: 0.9rem;
        border-top: 4px solid #F36F21;
    }

    .dlh-dark-panel h4 {
        color: #FFFFFF;
        font-size: 1.08rem;
        font-weight: 700;
        margin: 0 0 0.35rem 0;
    }

    .dlh-dark-panel p {
        color: #CBD5E1;
        font-size: 0.85rem;
        margin: 0;
        line-height: 1.45;
    }

    .dlh-badge-orange {
        display: inline-block;
        background-color: #F36F21;
        color: #FFFFFF;
        font-size: 0.72rem;
        font-weight: 700;
        padding: 0.2rem 0.6rem;
        border-radius: 6px;
        margin-bottom: 0.5rem;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }

    /* Banner Keputusan Biner */
    .status-card {
        padding: 1.15rem 1.4rem;
        border-radius: 12px;
        color: #FFFFFF;
        margin-bottom: 1.1rem;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.08);
    }

    .status-green {
        background: linear-gradient(135deg, #1C4526 0%, #1E8449 100%);
        border-left: 8px solid #145A32;
    }

    .status-red-black {
        background: linear-gradient(135deg, #922B21 0%, #1C1C1C 100%);
        border-left: 8px solid #000000;
    }

    .status-amber {
        background: linear-gradient(135deg, #B7950B 0%, #9A7D0A 100%);
        border-left: 8px solid #7D6608;
    }

    .status-title {
        font-size: 1.3rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.01em;
    }

    .status-sub {
        font-size: 0.9rem;
        margin-top: 0.35rem;
        opacity: 0.95;
    }

    /* Tombol Submit Streamlit warna Oranye DLH */
    div.stButton > button, div.stFormSubmitButton > button {
        background-color: #F36F21 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        padding: 0.55rem 1.25rem !important;
    }

    div.stButton > button:hover, div.stFormSubmitButton > button:hover {
        background-color: #D95B12 !important;
        color: #FFFFFF !important;
    }

    /* Footer Institusional */
    .dlh-footer {
        margin-top: 2.5rem;
        padding: 1.25rem 1.5rem;
        background-color: #F8FAFC;
        border-top: 2px solid #F36F21;
        border-radius: 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 0.75rem;
        font-size: 0.82rem;
        color: #475569;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_dlh_navbar() -> None:
    """Merender header navigasi resmi bergaya DLH Provinsi DKI Jakarta + logo vektor AmbangAman."""
    st.markdown(
        """
        <div class="dlh-navbar">
            <div class="dlh-brand-group">
                <!-- Logo Vektor AmbangAman (Hijau Hutan #1C4526 & Navy #21384A) -->
                <svg width="42" height="42" viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
                    <path d="M46 42C36 42 28 50 28 60" stroke="#21384A" stroke-width="6" stroke-linecap="round"/>
                    <circle cx="43" cy="57" r="9" fill="#21384A"/>
                    <path d="M14 82L34 62H48L62 48H74L88 34" stroke="#1C4526" stroke-width="8" stroke-linecap="square"/>
                    <path d="M46 82H86V46L70 62L60 52" stroke="#21384A" stroke-width="7" stroke-linecap="square"/>
                </svg>
                <div class="dlh-title-block">
                    <div class="ambang-wordmark">
                        <span class="ambang-green">Ambang</span><span class="ambang-navy">Aman</span>
                    </div>
                    <div style="font-size: 0.72rem; color: #64748B; font-weight: 600;">
                        Geotechnical Slope Intelligence
                    </div>
                </div>
                <div class="dlh-divider-v"></div>
                <div class="dlh-title-block">
                    <div class="dlh-instansi">Dinas Lingkungan Hidup</div>
                    <div class="dlh-provinsi">Provinsi DKI Jakarta · UPST Bantargebang</div>
                </div>
            </div>
            <div class="dlh-nav-links">
                <span>Beranda</span>
                <span class="dlh-nav-active">Program · Sampah ▾</span>
                <span>Publikasi Data ▾</span>
                <span>Layanan UPST ▾</span>
                <span>Seputar DLH ▾</span>
            </div>
            <div class="dlh-pill-btn">Portal Operasi 24 Jam</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero_and_feature_cards() -> None:
    """Merender hero portal dan 4 kartu fitur berikon oranye khas lingkunganhidup.jakarta.go.id."""
    st.markdown(
        """
        <div class="hero-banner">
            <div class="breadcrumb-text">
                Beranda / Program / Pengelolaan Sampah Terintegrasi / <span>AmbangAman TPST Bantargebang</span>
            </div>
            <h1 class="hero-main-title">
                AmbangAman — Sistem Deteksi Kemiringan Lereng TPST Bantargebang
            </h1>
            <p class="hero-subtitle">
                Evaluasi visual kelayakan operasi dan penutupan permanen zona timbunan sampah berbasis Computer Vision
                untuk mendukung keselamatan operasional <b>UPST Dinas Lingkungan Hidup Provinsi DKI Jakarta</b>.
            </p>
        </div>

        <div class="dlh-service-grid">
            <div class="dlh-service-card">
                <div class="dlh-orange-icon">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.2">
                        <path d="M3 6h18M8 6V4h8v2M6 6l1 14h10l1-14"/>
                    </svg>
                </div>
                <div class="dlh-card-title">4 Titik Buang Aktif (24 Jam)</div>
                <div class="dlh-card-desc">Zona I, Zona II (Barat/Timur), & Zona V (Barat/Utara) beroperasi serentak tanpa rotasi.</div>
            </div>
            <div class="dlh-service-card">
                <div class="dlh-orange-icon">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.2">
                        <rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>
                    </svg>
                </div>
                <div class="dlh-card-title">Terminasi Permanen Terkunci</div>
                <div class="dlh-card-desc">Zona III & Zona IV dikunci otomatis Tutup Permanen karena kapasitas penuh & risiko longsor.</div>
            </div>
            <div class="dlh-service-card">
                <div class="dlh-orange-icon">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.2">
                        <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7z"/><circle cx="12" cy="12" r="3"/>
                    </svg>
                </div>
                <div class="dlh-card-title">Inspeksi Visual Real-Time</div>
                <div class="dlh-card-desc">Pra-skrining kualitas citra, pemotongan ROI lereng, & estimasi sudut kemiringan &lt; 3 detik.</div>
            </div>
            <div class="dlh-service-card">
                <div class="dlh-orange-icon">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.2">
                        <path d="M9 12l2 2 4-4"/><circle cx="12" cy="12" r="9"/>
                    </svg>
                </div>
                <div class="dlh-card-title">Keputusan Biner Tegas</div>
                <div class="dlh-card-desc">Status <b>Layak Lanjut Beroperasi</b> (Hijau) atau <b>Tutup Permanen</b> (Merah/Hitam).</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


from ui_theme import apply_theme, render_dlh_navbar, render_hero_and_feature_cards

apply_theme()


@st.cache_resource
def get_inference_model() -> SlopeInferenceModel:
    return SlopeInferenceModel()


def init_session_state() -> None:
    if "zone_statuses" not in st.session_state:
        st.session_state["zone_statuses"] = {
            zone_id: info["default_status"] for zone_id, info in ZONES.items()
        }
    if "selected_zone" not in st.session_state:
        st.session_state["selected_zone"] = "ZONA_I"


def render_status_banner(decision: DecisionResult) -> None:
    css_class = {
        "green": "status-green",
        "red_black": "status-red-black",
        "amber": "status-amber",
    }[decision.color_theme]

    st.markdown(
        f"""
        <div class="status-card {css_class}">
            <div class="status-title">{decision.zone_name} — {decision.final_status.upper()}</div>
            <div class="status-sub">{decision.reason}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    init_session_state()
    model = get_inference_model()

    render_dlh_navbar()
    render_hero_and_feature_cards()

    if model.nn_model is not None and model.ml_model is not None:
        st.success("Status Mesin AI AmbangAman: Model Hybrid Ensemble (MobileNetV2 + ML) aktif dan terintegrasi.")
    elif model.nn_model is not None:
        st.success("Status Mesin AI AmbangAman: Model Neural Network (MobileNetV2) aktif dan terintegrasi.")
    elif model.load_error:
        st.warning(f"Catatan Model: Berjalan dengan kalkulasi sudut geometris ({model.load_error}).")
    else:
        st.info(
            "Status Integrasi: Berjalan dalam **Mode Simulasi** (menunggu artefak model final). "
            "Seluruh alur pra-pemrosesan, overlay kemiringan, penguncian Zona III & IV, dan arsip data aktif."
        )

    col_map, col_panel = st.columns([1.15, 1.0], gap="large")

    zone_ids = list(ZONES.keys())
    zone_labels = {
        zid: (
            f"{ZONES[zid]['name']} — [TERKUNCI: TUTUP PERMANEN]"
            if ZONES[zid]["locked_permanent_closure"]
            else f"{ZONES[zid]['name']} — [Zona Aktif 24 Jam]"
        )
        for zid in zone_ids
    }

    with col_map:
        st.markdown("#### Peta Zonasi Operasional TPST Bantargebang")
        selected_zone_id = st.selectbox(
            "Pilih Zona Inspeksi Lapangan",
            options=zone_ids,
            index=zone_ids.index(st.session_state["selected_zone"]),
            format_func=lambda zid: zone_labels[zid],
        )
        st.session_state["selected_zone"] = selected_zone_id

        fig_map = build_zoning_map(
            zone_statuses=st.session_state["zone_statuses"],
            selected_zone_id=selected_zone_id,
        )
        st.plotly_chart(fig_map, use_container_width=True)

        st.markdown(
            "**Legenda Status Biner:** "
            "Hijau = **Layak Lanjut Beroperasi (24 Jam)** · "
            "Merah / Hitam = **Tutup Permanen** (Hitam = Terkunci Otomatis Zona III & IV)"
        )

    selected_zone = ZONES[selected_zone_id]

    with col_panel:
        badge_label = "Zona Terminasi Permanen" if selected_zone["locked_permanent_closure"] else "Titik Buang Aktif 24 Jam"
        st.markdown(
            f"""
            <div class="dlh-dark-panel">
                <span class="dlh-badge-orange">{badge_label}</span>
                <h4>Panel Inspeksi Visual: {selected_zone['name']}</h4>
                <p>{selected_zone['description']}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        with st.expander("Standar Pengambilan Foto Lereng (SOP Lapangan)", expanded=True):
            st.markdown(
                """
                1. **Orientasi Kamera:** Arahkan **tegak lurus** menghadap profil lereng timbunan sampah.
                2. **Pencahayaan:** Ambil citra pada kondisi cahaya memadai (hindari foto malam gelap atau silau ekstrem).
                3. **Jarak Aman:** Berdiri pada jarak aman pengamatan sehingga profil kemiringan terlihat utuh dan fokus.
                """
            )

        if selected_zone["locked_permanent_closure"]:
            locked_decision = evaluate_zone_decision(selected_zone_id, inference_result=None)
            render_status_banner(locked_decision)
            st.error(f"**Instruksi Pos Kontrol:** {locked_decision.control_room_instruction}")
            st.caption(
                "Catatan Pengujian: Anda tetap dapat mengunggah foto di bawah untuk memverifikasi bahwa aturan absolut "
                "mengunci status Tutup Permanen pada zona ini tanpa memandang hasil citra."
            )

        uploaded_file = st.file_uploader(
            f"Unggah Citra Inspeksi Lereng ({selected_zone['name']})",
            type=["jpg", "jpeg", "png"],
            key=f"uploader_{selected_zone_id}",
        )

    if uploaded_file is not None:
        st.divider()
        st.subheader("Hasil Evaluasi AmbangAman & Rekomendasi Keputusan")

        total_start = time.perf_counter()
        pil_image = Image.open(uploaded_file)

        if selected_zone["locked_permanent_closure"]:
            decision = evaluate_zone_decision(selected_zone_id, inference_result=None)
            total_elapsed = time.perf_counter() - total_start
            render_status_banner(decision)

            c_img, c_info = st.columns([1, 1])
            with c_img:
                st.image(pil_image, caption=f"Citra diunggah untuk {selected_zone['name']}", use_container_width=True)
            with c_info:
                st.error(f"**Instruksi Pos Kontrol & Pengatur Lalu Lintas Truk:**\n\n{decision.control_room_instruction}")
                st.warning(f"**Catatan Manajemen UPST DLH DKI Jakarta:**\n\n{decision.management_note}")
                st.caption(f"Waktu respons sistem ujung-ke-ujung: {total_elapsed:.2f} detik (target < 5 detik)")
        else:
            prep = run_preprocessing_pipeline(pil_image)

            if not prep.is_valid:
                st.error(f"**Validasi Kualitas Citra Gagal:** {prep.rejection_reason}")
                st.image(prep.original_rgb, caption="Foto ditolak oleh modul pra-skrining", width=420)
            else:
                inf = model.predict(
                    roi_bgr=prep.roi_bgr,
                    enhanced_bgr=prep.enhanced_bgr,
                    slope_threshold_deg=SLOPE_THRESHOLD_DEG,
                )

                decision = evaluate_zone_decision(
                    zone_id=selected_zone_id,
                    inference_result=inf,
                    confidence_threshold=CONFIDENCE_THRESHOLD,
                )
                total_elapsed = time.perf_counter() - total_start

                render_status_banner(decision)

                k1, k2, k3, k4 = st.columns(4)
                k1.metric("Estimasi Sudut Kemiringan", f"{inf.estimated_angle_deg:.1f}°")
                k2.metric("Skor Keyakinan Model", f"{inf.confidence_score * 100:.0f}%")
                k3.metric("Waktu Inferensi", f"{inf.inference_time_sec:.2f} dtk", "Target < 3 dtk")
                k4.metric("Waktu Respons Total", f"{total_elapsed:.2f} dtk", "Target < 5 dtk")

                v1, v2 = st.columns(2)
                with v1:
                    st.image(
                        prep.original_rgb,
                        caption="Citra Lapangan Asli",
                        use_container_width=True,
                    )
                with v2:
                    st.image(
                        inf.overlay_image_rgb,
                        caption="Hasil Inspeksi (Area Minat ROI + Overlay Garis Kemiringan Lereng)",
                        use_container_width=True,
                    )

                i1, i2 = st.columns(2)
                with i1:
                    st.markdown("**Instruksi Pos Kontrol & Pengatur Lalu Lintas Truk**")
                    if decision.color_theme == "green":
                        st.success(decision.control_room_instruction)
                    elif decision.color_theme == "red_black":
                        st.error(decision.control_room_instruction)
                    else:
                        st.warning(decision.control_room_instruction)
                with i2:
                    st.markdown("**Catatan Manajemen UPST DLH DKI Jakarta**")
                    st.info(decision.management_note)

                st.markdown("### Verifikasi Akhir Petugas Lapangan (Human-in-the-Loop)")
                if decision.requires_human_verification:
                    st.warning(
                        "Wajib verifikasi akhir oleh petugas/insinyur lapangan sebelum status disahkan secara resmi."
                    )

                with st.form(key=f"verify_form_{selected_zone_id}"):
                    default_idx = 1 if decision.final_status == STATUS_TUTUP else 0
                    verified_status = st.radio(
                        "Keputusan Final Terverifikasi",
                        options=[STATUS_LAYAK, STATUS_TUTUP],
                        index=default_idx,
                        horizontal=True,
                    )
                    f1, f2 = st.columns(2)
                    with f1:
                        operator_name = st.text_input(
                            "Nama Petugas / Insinyur Lapangan",
                            placeholder="Contoh: Pengawas Shift 1 UPST",
                        )
                    with f2:
                        operator_notes = st.text_input(
                            "Catatan Kondisi Lapangan",
                            placeholder="Contoh: Kondisi hujan / kontur retak",
                        )

                    submitted = st.form_submit_button("Sahkan Keputusan & Simpan ke Arsip Data")
                    if submitted:
                        saved_path = save_verified_inspection(
                            zone_id=selected_zone_id,
                            zone_name=selected_zone["name"],
                            estimated_angle_deg=inf.estimated_angle_deg,
                            confidence_score=inf.confidence_score,
                            system_recommendation=decision.final_status,
                            verified_status=verified_status,
                            operator_name=operator_name,
                            operator_notes=operator_notes,
                            original_rgb=prep.original_rgb,
                        )
                        st.session_state["zone_statuses"][selected_zone_id] = verified_status
                        st.success(
                            f"Keputusan **{verified_status}** untuk {selected_zone['name']} telah disahkan dan "
                            f"diarsipkan ke `{saved_path.name}` untuk kalibrasi serta retraining berkala."
                        )
                        st.rerun()

    st.divider()
    st.subheader("Publikasi Data: Arsip Riwayat Inspeksi per Zona")
    filter_options = ["SEMUA"] + zone_ids
    selected_filter = st.selectbox(
        "Filter Riwayat Berdasarkan Zona",
        options=filter_options,
        format_func=lambda x: "Semua Zona TPST Bantargebang" if x == "SEMUA" else ZONES[x]["name"],
    )
    history_df = load_inspection_history(selected_filter)
    if history_df.empty:
        st.caption("Belum ada data inspeksi terverifikasi yang tersimpan.")
    else:
        st.dataframe(history_df, use_container_width=True, hide_index=True)

    st.markdown(
        """
        <div class="dlh-footer">
            <div>
                <b>AmbangAman</b> — Sistem Deteksi Kemiringan Lereng TPST Bantargebang
            </div>
            <div>
                Unit Pengelola Sampah Terpadu (UPST) · <b>Dinas Lingkungan Hidup Provinsi DKI Jakarta</b>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()