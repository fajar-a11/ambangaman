"""Pipeline pra-pemrosesan citra: validasi kualitas (blur & eksposur), pemotongan ROI, dan kontras adaptif."""

from dataclasses import dataclass
from typing import Optional
import cv2
import numpy as np
from PIL import Image

from src.config import (
    BLUR_VARIANCE_THRESHOLD,
    MIN_BRIGHTNESS_THRESHOLD,
    ROI_TOP_CROP_RATIO,
)


@dataclass
class PreprocessResult:
    is_valid: bool
    rejection_reason: Optional[str]
    original_rgb: np.ndarray
    roi_bgr: Optional[np.ndarray]
    enhanced_bgr: Optional[np.ndarray]
    blur_variance: float
    mean_brightness: float


def check_blur_laplacian(image_bgr: np.ndarray) -> float:
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def check_brightness(image_bgr: np.ndarray) -> float:
    gray = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2GRAY)
    return float(np.mean(gray))


def crop_roi_exclude_sky(image_bgr: np.ndarray, top_crop_ratio: float = ROI_TOP_CROP_RATIO) -> np.ndarray:
    height = image_bgr.shape[0]
    crop_start = int(height * top_crop_ratio)
    return image_bgr[crop_start:, :, :].copy()


def apply_adaptive_contrast(image_bgr: np.ndarray) -> np.ndarray:
    lab = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2LAB)
    l_channel, a_channel, b_channel = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l_enhanced = clahe.apply(l_channel)
    merged = cv2.merge((l_enhanced, a_channel, b_channel))
    return cv2.cvtColor(merged, cv2.COLOR_LAB2BGR)


def run_preprocessing_pipeline(pil_image: Image.Image) -> PreprocessResult:
    original_rgb = np.array(pil_image.convert("RGB"))
    image_bgr = cv2.cvtColor(original_rgb, cv2.COLOR_RGB2BGR)

    mean_brightness = check_brightness(image_bgr)
    if mean_brightness < MIN_BRIGHTNESS_THRESHOLD:
        return PreprocessResult(
            is_valid=False,
            rejection_reason=(
                f"Foto ditolak karena terlalu gelap / eksposur buruk (kecerahan {mean_brightness:.1f}, "
                f"minimal {MIN_BRIGHTNESS_THRESHOLD:.0f}). Ambil ulang foto dengan pencahayaan memadai."
            ),
            original_rgb=original_rgb,
            roi_bgr=None,
            enhanced_bgr=None,
            blur_variance=0.0,
            mean_brightness=mean_brightness,
        )

    blur_variance = check_blur_laplacian(image_bgr)
    if blur_variance < BLUR_VARIANCE_THRESHOLD:
        return PreprocessResult(
            is_valid=False,
            rejection_reason=(
                f"Foto ditolak karena buram/tidak fokus (ketajaman {blur_variance:.1f}, "
                f"minimal {BLUR_VARIANCE_THRESHOLD:.0f}). Ambil ulang foto dengan posisi kamera stabil."
            ),
            original_rgb=original_rgb,
            roi_bgr=None,
            enhanced_bgr=None,
            blur_variance=blur_variance,
            mean_brightness=mean_brightness,
        )

    roi_bgr = crop_roi_exclude_sky(image_bgr)
    enhanced_bgr = apply_adaptive_contrast(roi_bgr)

    return PreprocessResult(
        is_valid=True,
        rejection_reason=None,
        original_rgb=original_rgb,
        roi_bgr=roi_bgr,
        enhanced_bgr=enhanced_bgr,
        blur_variance=blur_variance,
        mean_brightness=mean_brightness,
    )