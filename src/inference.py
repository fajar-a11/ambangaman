"""Modul inferensi hybrid ensemble (MobileNetV2 + ML) untuk deteksi kemiringan lereng TPST."""

from dataclasses import dataclass
import json
from pathlib import Path
import pickle
import time
import cv2
import joblib
import numpy as np
import tensorflow as tf

from src.config import (
    KERAS_MODEL_PATH,
    LERENG_CONFIG_PATH,
    ML_MODEL_PATH,
    SCALER_PATH,
    SLOPE_THRESHOLD_DEG,
)


@dataclass
class InferenceResult:
    predicted_class: str
    estimated_angle_deg: float
    confidence_score: float
    overlay_image_rgb: np.ndarray
    inference_time_sec: float
    is_dummy_mode: bool


def _load_serialized_file(path: Path):
    """Muat file .pkl/.joblib menggunakan joblib, dengan fallback pickle."""
    try:
        return joblib.load(path)
    except Exception:
        with open(path, "rb") as f:
            return pickle.load(f)


class SlopeInferenceModel:
    def __init__(
        self,
        config_path: Path = LERENG_CONFIG_PATH,
        keras_path: Path = KERAS_MODEL_PATH,
        ml_path: Path = ML_MODEL_PATH,
        scaler_path: Path = SCALER_PATH,
    ):
        self.config_path = Path(config_path)
        self.keras_path = Path(keras_path)
        self.ml_path = Path(ml_path)
        self.scaler_path = Path(scaler_path)

        self.cfg = {}
        self.nn_model = None
        self.ml_model = None
        self.scaler = None
        self.is_dummy_mode = True
        self.load_error = None

        self._load_models()

    def _load_models(self) -> None:
        try:
            if self.config_path.exists():
                with open(self.config_path, "r", encoding="utf-8") as f:
                    self.cfg = json.load(f)

            if self.keras_path.exists():
                self.nn_model = tf.keras.models.load_model(str(self.keras_path))
                self.is_dummy_mode = False
            else:
                self.load_error = f"File model Keras tidak ditemukan: {self.keras_path.name}"

            if self.ml_path.exists():
                loaded_ml = _load_serialized_file(self.ml_path)
                if isinstance(loaded_ml, dict) and "model" in loaded_ml:
                    self.ml_model = loaded_ml["model"]
                else:
                    self.ml_model = loaded_ml

            if self.scaler_path.exists():
                self.scaler = _load_serialized_file(self.scaler_path)

        except Exception as e:
            self.nn_model = None
            self.ml_model = None
            self.is_dummy_mode = True
            self.load_error = str(e)

    def _extract_overlay_lines(self, enhanced_bgr: np.ndarray) -> tuple[float, list[tuple]]:
        """Ekstraksi garis Hough untuk overlay visual dan estimasi sudut laporan."""
        gray = cv2.cvtColor(enhanced_bgr, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)

        h, w = gray.shape[:2]
        min_line_len = max(30, int(min(h, w) * 0.12))
        lines = cv2.HoughLinesP(
            edges,
            rho=1,
            theta=np.pi / 180,
            threshold=45,
            minLineLength=min_line_len,
            maxLineGap=20,
        )

        slope_angles = []
        selected_lines = []
        if lines is not None:
            for line in lines[:, 0, :]:
                x1, y1, x2, y2 = line
                dx = abs(x2 - x1)
                dy = abs(y2 - y1)
                angle = float(np.degrees(np.arctan2(dy, dx)))
                if 5.0 <= angle <= 82.0:
                    length = float(np.hypot(dx, dy))
                    slope_angles.append((angle, length))
                    selected_lines.append((x1, y1, x2, y2, angle, length))

        if slope_angles:
            total_len = sum(item[1] for item in slope_angles)
            dominant_angle = float(sum(a * l for a, l in slope_angles) / max(total_len, 1e-6))
        else:
            dominant_angle = 0.0

        return round(dominant_angle, 1), selected_lines

    def _extract_ml_features(self, gray_img: np.ndarray) -> np.ndarray:
        """Ekstraksi 15 fitur CV untuk model ML pendamping."""
        blurred = cv2.GaussianBlur(gray_img, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)

        lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=40, minLineLength=25, maxLineGap=10)
        hough_angles = []
        if lines is not None:
            for x1, y1, x2, y2 in lines[:, 0]:
                angle = abs(np.degrees(np.arctan2(y2 - y1, x2 - x1)))
                hough_angles.append(180 - angle if angle > 90 else angle)

        hough_mean = float(np.mean(hough_angles)) if hough_angles else 0.0
        hough_std = float(np.std(hough_angles)) if hough_angles else 0.0
        hough_max = float(np.max(hough_angles)) if hough_angles else 0.0

        sobelx = cv2.Sobel(blurred, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(blurred, cv2.CV_64F, 0, 1, ksize=3)
        magnitude = np.hypot(sobelx, sobely)
        sobel_angles = np.degrees(np.arctan2(np.abs(sobely), np.abs(sobelx) + 1e-6))

        strong_mask = magnitude > np.percentile(magnitude, 75)
        valid_angles = sobel_angles[strong_mask] if np.any(strong_mask) else sobel_angles.flatten()

        sobel_mean = float(np.mean(valid_angles))
        sobel_std = float(np.std(valid_angles))
        sobel_median = float(np.median(valid_angles))

        hist, _ = np.histogram(valid_angles, bins=6, range=(0.0, 90.0))
        hist_norm = (hist / (hist.sum() + 1e-6)).tolist()

        third = edges.shape[0] // 3
        edge_top = float(np.mean(edges[:third, :] > 0))
        edge_mid = float(np.mean(edges[third : 2 * third, :] > 0))
        edge_bot = float(np.mean(edges[2 * third :, :] > 0))

        target_len = len(self.cfg.get("feature_cols", [])) or 15
        feats = np.array(
            [
                hough_mean,
                hough_std,
                hough_max,
                sobel_mean,
                sobel_std,
                sobel_median,
                *hist_norm,
                edge_top,
                edge_mid,
                edge_bot,
            ],
            dtype=np.float32,
        )
        if len(feats) > target_len:
            feats = feats[:target_len]
        elif len(feats) < target_len:
            feats = np.pad(feats, (0, target_len - len(feats)))
        return feats.reshape(1, -1)

    def _draw_overlay(
        self,
        roi_bgr: np.ndarray,
        selected_lines: list[tuple],
        estimated_angle: float,
        predicted_class: str,
    ) -> np.ndarray:
        overlay_bgr = roi_bgr.copy()
        line_color = (33, 43, 146) if predicted_class == "Curam/Kritis" else (73, 132, 30)

        sorted_lines = sorted(selected_lines, key=lambda item: item[5], reverse=True)
        for x1, y1, x2, y2, _, _ in sorted_lines[:12]:
            cv2.line(overlay_bgr, (x1, y1), (x2, y2), line_color, 3, cv2.LINE_AA)

        label_text = f"Estimasi Kemiringan: {estimated_angle:.1f} deg | {predicted_class}"
        cv2.putText(overlay_bgr, label_text, (16, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 4, cv2.LINE_AA)
        cv2.putText(overlay_bgr, label_text, (16, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.8, line_color, 2, cv2.LINE_AA)
        return cv2.cvtColor(overlay_bgr, cv2.COLOR_BGR2RGB)

    def predict(
        self,
        roi_bgr: np.ndarray,
        enhanced_bgr: np.ndarray,
        slope_threshold_deg: float = SLOPE_THRESHOLD_DEG,
    ) -> InferenceResult:
        start_time = time.perf_counter()
        estimated_angle, selected_lines = self._extract_overlay_lines(enhanced_bgr)

        if self.nn_model is not None:
            img_size = tuple(self.cfg.get("img_size", [224, 224]))
            roi_resized = cv2.resize(roi_bgr, img_size, interpolation=cv2.INTER_AREA)
            roi_rgb = cv2.cvtColor(roi_resized, cv2.COLOR_BGR2RGB).astype(np.float32)

            prob_nn = float(self.nn_model.predict(np.expand_dims(roi_rgb, axis=0), verbose=0)[0][0])

            if self.ml_model is not None:
                feats = self._extract_ml_features(cv2.cvtColor(roi_resized, cv2.COLOR_BGR2GRAY))
                if self.scaler is not None:
                    feats = self.scaler.transform(feats)

                if hasattr(self.ml_model, "predict_proba"):
                    prob_ml = float(self.ml_model.predict_proba(feats)[0][1])
                else:
                    prob_ml = float(self.ml_model.predict(feats)[0])

                weight_nn = float(self.cfg.get("weight_nn", 0.85))
                weight_ml = float(self.cfg.get("weight_ml", 0.15))
                score = (weight_nn * prob_nn) + (weight_ml * prob_ml)
                threshold = float(self.cfg.get("final_threshold", 0.45))
            else:
                score = prob_nn
                threshold = float(self.cfg.get("nn_threshold", 0.45))

            if score >= threshold:
                predicted_class = "Curam/Kritis"
                confidence = round(score, 2)
            else:
                predicted_class = "Landai/Layak"
                confidence = round(1.0 - score, 2)
        else:
            predicted_class = "Curam/Kritis" if estimated_angle >= slope_threshold_deg else "Landai/Layak"
            confidence = 0.75 if selected_lines else 0.40

        overlay_rgb = self._draw_overlay(roi_bgr, selected_lines, estimated_angle, predicted_class)
        elapsed = time.perf_counter() - start_time

        return InferenceResult(
            predicted_class=predicted_class,
            estimated_angle_deg=estimated_angle,
            confidence_score=confidence,
            overlay_image_rgb=overlay_rgb,
            inference_time_sec=elapsed,
            is_dummy_mode=self.is_dummy_mode,
        )