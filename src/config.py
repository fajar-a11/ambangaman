"""Konfigurasi zona operasional TPST Bantargebang dan parameter ambang batas sistem."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"
INSPECTIONS_DIR = BASE_DIR / "data" / "inspections"
INSPECTION_LOG_PATH = INSPECTIONS_DIR / "inspection_log.csv"

# Path aset model dari Naufal (sesuaikan nama 2 file ML/scaler dengan nama aslinya di folder models/)
LERENG_CONFIG_PATH = MODELS_DIR / "config_lereng.json"
KERAS_MODEL_PATH = MODELS_DIR / "MobileNetV2_Lereng_TPST.keras"
ML_MODEL_PATH = MODELS_DIR / "model_ml_lereng.pkl"
SCALER_PATH = MODELS_DIR / "scaler_lereng.pkl"
MODEL_ARTIFACT_PATH = ML_MODEL_PATH

# Parameter ambang batas (disesuaikan dengan config_lereng.json)
SLOPE_THRESHOLD_DEG = 30.0
CONFIDENCE_THRESHOLD = 0.65
BLUR_VARIANCE_THRESHOLD = 100.0
MIN_BRIGHTNESS_THRESHOLD = 45.0
ROI_TOP_CROP_RATIO = 0.22

# Label keputusan biner
STATUS_LAYAK = "Layak Lanjut Beroperasi"
STATUS_TUTUP = "Tutup Permanen"
STATUS_ULANG = "Perlu Inspeksi Ulang"

# Definisi zona operasional lapangan TPST Bantargebang
ZONES = {
    "ZONA_I": {
        "name": "Zona I",
        "group": "Zona Aktif",
        "locked_permanent_closure": False,
        "default_status": STATUS_LAYAK,
        "description": "Titik buang aktif beroperasi 24 jam penuh tanpa sistem rotasi harian.",
        "polygon_x": [0.5, 3.2, 3.2, 0.5, 0.5],
        "polygon_y": [5.5, 5.5, 8.5, 8.5, 5.5],
        "center": (1.85, 7.0),
    },
    "ZONA_II_BARAT": {
        "name": "Zona II (Sisi Barat)",
        "group": "Zona Aktif",
        "locked_permanent_closure": False,
        "default_status": STATUS_LAYAK,
        "description": "Titik buang aktif sisi barat beroperasi 24 jam penuh tanpa sistem rotasi harian.",
        "polygon_x": [3.6, 5.4, 5.4, 3.6, 3.6],
        "polygon_y": [5.5, 5.5, 8.5, 8.5, 5.5],
        "center": (4.5, 7.0),
    },
    "ZONA_II_TIMUR": {
        "name": "Zona II (Sisi Timur)",
        "group": "Zona Aktif",
        "locked_permanent_closure": False,
        "default_status": STATUS_LAYAK,
        "description": "Titik buang aktif sisi timur beroperasi 24 jam penuh tanpa sistem rotasi harian.",
        "polygon_x": [5.5, 7.3, 7.3, 5.5, 5.5],
        "polygon_y": [5.5, 5.5, 8.5, 8.5, 5.5],
        "center": (6.4, 7.0),
    },
    "ZONA_III": {
        "name": "Zona III",
        "group": "Zona Terminasi Permanen",
        "locked_permanent_closure": True,
        "default_status": STATUS_TUTUP,
        "description": "Tutup permanen (terkunci otomatis): kapasitas daya tampung penuh dan berpotensi longsor.",
        "polygon_x": [0.5, 3.6, 3.6, 0.5, 0.5],
        "polygon_y": [1.5, 1.5, 4.8, 4.8, 1.5],
        "center": (2.05, 3.15),
    },
    "ZONA_IV": {
        "name": "Zona IV",
        "group": "Zona Terminasi Permanen",
        "locked_permanent_closure": True,
        "default_status": STATUS_TUTUP,
        "description": "Tutup permanen (terkunci otomatis): kapasitas daya tampung penuh dan berpotensi longsor.",
        "polygon_x": [4.0, 6.8, 6.8, 4.0, 4.0],
        "polygon_y": [1.5, 1.5, 4.8, 4.8, 1.5],
        "center": (5.4, 3.15),
    },
    "ZONA_V_UTARA": {
        "name": "Zona V (Sisi Utara)",
        "group": "Zona Aktif",
        "locked_permanent_closure": False,
        "default_status": STATUS_LAYAK,
        "description": "Titik buang aktif sisi utara beroperasi 24 jam penuh tanpa sistem rotasi harian.",
        "polygon_x": [7.7, 10.5, 10.5, 7.7, 7.7],
        "polygon_y": [5.2, 5.2, 8.5, 8.5, 5.2],
        "center": (9.1, 6.85),
    },
    "ZONA_V_BARAT": {
        "name": "Zona V (Sisi Barat)",
        "group": "Zona Aktif",
        "locked_permanent_closure": False,
        "default_status": STATUS_LAYAK,
        "description": "Titik buang aktif sisi barat beroperasi 24 jam penuh tanpa sistem rotasi harian.",
        "polygon_x": [7.7, 10.5, 10.5, 7.7, 7.7],
        "polygon_y": [1.5, 1.5, 4.9, 4.9, 1.5],
        "center": (9.1, 3.2),
    },
}