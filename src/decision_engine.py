"""Mesin aturan penentu keputusan biner (Decision Rules Engine) dan penguncian absolut Zona III & IV."""

from dataclasses import dataclass
from typing import Optional

from src.config import (
    CONFIDENCE_THRESHOLD,
    STATUS_LAYAK,
    STATUS_TUTUP,
    STATUS_ULANG,
    ZONES,
)
from src.inference import InferenceResult


@dataclass
class DecisionResult:
    zone_id: str
    zone_name: str
    final_status: str
    color_theme: str
    is_locked_zone: bool
    requires_human_verification: bool
    control_room_instruction: str
    management_note: str
    reason: str


def evaluate_zone_decision(
    zone_id: str,
    inference_result: Optional[InferenceResult] = None,
    confidence_threshold: float = CONFIDENCE_THRESHOLD,
) -> DecisionResult:
    zone = ZONES[zone_id]

    if zone["locked_permanent_closure"]:
        return DecisionResult(
            zone_id=zone_id,
            zone_name=zone["name"],
            final_status=STATUS_TUTUP,
            color_theme="red_black",
            is_locked_zone=True,
            requires_human_verification=False,
            control_room_instruction=(
                f"DILARANG MASUK: Arahkan seluruh armada truk menjauhi {zone['name']} "
                "dan alihkan ke titik buang aktif yang berstatus Layak Lanjut Beroperasi."
            ),
            management_note=(
                f"{zone['name']} berstatus terminasi permanen terkunci karena kapasitas daya tampung penuh "
                "dan berisiko longsor apabila tetap menerima sampah."
            ),
            reason="Penguncian otomatis aturan absolut untuk Zona III dan Zona IV tanpa memandang hasil citra.",
        )

    if inference_result is None:
        return DecisionResult(
            zone_id=zone_id,
            zone_name=zone["name"],
            final_status=STATUS_ULANG,
            color_theme="amber",
            is_locked_zone=False,
            requires_human_verification=True,
            control_room_instruction="Tahan pembaruan status zona hingga foto inspeksi yang layak diunggah.",
            management_note="Belum terdapat hasil evaluasi citra yang valid.",
            reason="Citra belum tersedia atau gagal lolos pra-skrining kualitas.",
        )

    if inference_result.confidence_score < confidence_threshold:
        return DecisionResult(
            zone_id=zone_id,
            zone_name=zone["name"],
            final_status=STATUS_ULANG,
            color_theme="amber",
            is_locked_zone=False,
            requires_human_verification=True,
            control_room_instruction=(
                f"Skor keyakinan sistem ({inference_result.confidence_score * 100:.0f}%) berada di bawah ambang "
                f"batas ({confidence_threshold * 100:.0f}%). Minta pengawas lapangan mengambil foto ulang secara tegak lurus "
                "atau lakukan pengecekan visual langsung."
            ),
            management_note="Keputusan otomatis ditahan untuk mencegah kesalahan klasifikasi pada citra meragukan.",
            reason="Skor keyakinan model berada di bawah ambang batas kelayakan keputusan otomatis.",
        )

    if inference_result.predicted_class == "Curam/Kritis":
        return DecisionResult(
            zone_id=zone_id,
            zone_name=zone["name"],
            final_status=STATUS_TUTUP,
            color_theme="red_black",
            is_locked_zone=False,
            requires_human_verification=True,
            control_room_instruction=(
                f"PERINGATAN KRITIS: Hentikan sementara antrean truk menuju {zone['name']} "
                "dan tunggu pengesahan verifikasi akhir dari petugas/insinyur lapangan."
            ),
            management_note=(
                f"Profil kemiringan lereng {zone['name']} terdeteksi curam/ekstrem ({inference_result.estimated_angle_deg:.1f}°) "
                "dengan risiko longsor tinggi. Rekomendasi: penghentian operasi zona secara permanen setelah verifikasi akhir."
            ),
            reason="Kemiringan lereng melampaui batas aman dengan keyakinan model memenuhi ambang batas.",
        )

    return DecisionResult(
        zone_id=zone_id,
        zone_name=zone["name"],
        final_status=STATUS_LAYAK,
        color_theme="green",
        is_locked_zone=False,
        requires_human_verification=False,
        control_room_instruction=(
            f"OPERASIONAL NORMAL: {zone['name']} layak menerima pembuangan sampah secara operasional (24 jam)."
        ),
        management_note=(
            f"Profil kemiringan lereng {zone['name']} berada pada kategori landai/stabil "
            f"({inference_result.estimated_angle_deg:.1f}°) sesuai batas aman geoteknik lingkungan."
        ),
        reason="Kemiringan lereng terdeteksi landai/stabil dengan keyakinan model memenuhi ambang batas.",
    )