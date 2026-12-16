"""Modul inferensi model biner deteksi kemiringan lereng berbasis artefak pickle (.pkl)."""

from dataclasses import dataclass
from pathlib import Path
import pickle
import time
import cv2
import numpy as np
import pandas as pd

from src.config import MODEL_ARTIFACT_PATH, SLOPE_THRESHOLD_DEG


@dataclass
class InferenceResult:
    predicted_class: str
    estimated_angle_deg: float
    confidence_score: float
    overlay_image_rgb: np.ndarray
    inference_time_sec: float
    is_dummy_mode: bool


class SlopeInferenceModel:
    def __init__(self, model_path: Path = MODEL_ARTIFACT_PATH):
        self.model_path = model_path
        self.artifact = None
        self.model = None
        self.feature_names = ["dominant_angle_deg", "max_angle_deg", "angle_std_deg", "edge_density"]
        self.class_names = {0: "Landai/Layak", 1: "Curam/Kritis"}
        self.is_dummy_mode = True
        self.load_error = None
        self._load_model_if_available()

    def _load_model_if_available(self) -> None:
        if self.model_path.exists():
            try:
                with open(self.model_path, "rb") as f:
                    loaded = pickle.load(f)

                if isinstance(loaded, dict) and "model" in loaded:
                    self.artifact = loaded
                    self.model = loaded["model"]
                    self.feature_names = loaded.get("feature_names", self.feature_names)
                    self.class_names = loaded.get("class_names", self.class_names)
                    self.is_dummy_mode = bool(loaded.get("is_dummy_artifact", False))
                elif hasattr(loaded, "predict"):
                    self.model = loaded
                    self.is_dummy_mode = False
                else:
                    self.load_error = "Format isi file .pkl tidak dikenali."
            except Exception as e:
                self.model = None
                self.is_dummy_mode = True
                self.load_error = str(e)

    def _extract_visual_features(self, enhanced_bgr: np.ndarray) -> tuple[dict[str, float], list[tuple]]:
        gray = cv2.cvtColor(enhanced_bgr, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)
        edge_density = float(np.count_nonzero(edges)) / float(edges.size)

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
            angles_arr = np.array([a for a, _ in slope_angles])
            dominant_angle = float(sum(a * l for a, l in slope_angles) / max(total_len, 1e-6))
            max_angle = float(np.max(angles_arr))
            angle_std = float(np.std(angles_arr))
        else:
            dominant_angle, max_angle, angle_std = 0.0, 0.0, 0.0

        features = {
            "dominant_angle_deg": round(dominant_angle, 2),
            "max_angle_deg": round(max_angle, 2),
            "angle_std_deg": round(angle_std, 2),
            "edge_density": round(edge_density, 4),
        }
        return features, selected_lines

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
        features, selected_lines = self._extract_visual_features(enhanced_bgr)
        estimated_angle = round(features["dominant_angle_deg"], 1)

        if self.model is not None and selected_lines:
            feature_df = pd.DataFrame([[features[col] for col in self.feature_names]], columns=self.feature_names)
            pred_idx = int(self.model.predict(feature_df)[0])
            if hasattr(self.model, "predict_proba"):
                proba = self.model.predict_proba(feature_df)[0]
                confidence = round(float(proba[pred_idx]), 2)
            else:
                confidence = 0.85
            predicted_class = self.class_names.get(pred_idx, "Curam/Kritis" if pred_idx == 1 else "Landai/Layak")
        elif not selected_lines:
            predicted_class = "Landai/Layak"
            confidence = 0.40
        else:
            predicted_class = "Curam/Kritis" if estimated_angle >= slope_threshold_deg else "Landai/Layak"
            confidence = 0.75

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