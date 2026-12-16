"""Organisasi arsip bukti visual per zona dan penyimpanan feedback operator (Data to Growth)."""

from datetime import datetime
from pathlib import Path
from typing import Optional
import numpy as np
import pandas as pd
from PIL import Image

from src.config import INSPECTION_LOG_PATH, INSPECTIONS_DIR

LOG_COLUMNS = [
    "timestamp",
    "zone_id",
    "zone_name",
    "estimated_angle_deg",
    "confidence_score",
    "system_recommendation",
    "verified_status",
    "operator_name",
    "operator_notes",
    "image_path",
]


def save_verified_inspection(
    zone_id: str,
    zone_name: str,
    estimated_angle_deg: float,
    confidence_score: float,
    system_recommendation: str,
    verified_status: str,
    operator_name: str,
    operator_notes: str,
    original_rgb: np.ndarray,
) -> Path:
    zone_dir = INSPECTIONS_DIR / zone_id.lower()
    zone_dir.mkdir(parents=True, exist_ok=True)

    ts_file = datetime.now().strftime("%Y%m%d_%H%M%S")
    ts_display = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    image_filename = f"{zone_id.lower()}_{ts_file}.jpg"
    saved_image_path = zone_dir / image_filename

    Image.fromarray(original_rgb).save(saved_image_path, format="JPEG", quality=92)

    new_row = pd.DataFrame(
        [
            {
                "timestamp": ts_display,
                "zone_id": zone_id,
                "zone_name": zone_name,
                "estimated_angle_deg": round(estimated_angle_deg, 1),
                "confidence_score": round(confidence_score, 2),
                "system_recommendation": system_recommendation,
                "verified_status": verified_status,
                "operator_name": operator_name.strip() or "Petugas Lapangan",
                "operator_notes": operator_notes.strip() or "-",
                "image_path": str(saved_image_path.relative_to(INSPECTIONS_DIR.parent.parent)),
            }
        ]
    )

    INSPECTIONS_DIR.mkdir(parents=True, exist_ok=True)
    if INSPECTION_LOG_PATH.exists():
        df = pd.read_csv(INSPECTION_LOG_PATH)
        df = pd.concat([df, new_row], ignore_index=True)
    else:
        df = new_row

    df.to_csv(INSPECTION_LOG_PATH, index=False)
    return saved_image_path


def load_inspection_history(zone_id: Optional[str] = None) -> pd.DataFrame:
    if not INSPECTION_LOG_PATH.exists():
        return pd.DataFrame(columns=LOG_COLUMNS)

    df = pd.read_csv(INSPECTION_LOG_PATH)
    if zone_id and zone_id != "SEMUA":
        df = df[df["zone_id"] == zone_id]
    return df.sort_values(by="timestamp", ascending=False).reset_index(drop=True)