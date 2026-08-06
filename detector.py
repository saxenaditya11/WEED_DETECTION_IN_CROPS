"""
detector.py — Weed detection for video files.
Uses a YOLO model trained on crop/weed data. Draws red boxes on weeds only.
"""

from __future__ import annotations

import os
import time
import uuid
from pathlib import Path

import cv2
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent
CUSTOM_WEIGHTS = BASE_DIR / "models" / "weed_yolo26.pt"
FALLBACK_WEIGHTS = "yolo26n.pt"
OUTPUT_DIR = BASE_DIR / "static" / "output"

WEED_COLOUR_BGR = (0, 0, 255)  # red boxes on video frames


class WeedDetector:
    def __init__(self, conf: float = 0.25, imgsz: int = 640):
        self.conf = conf
        self.imgsz = imgsz

        if CUSTOM_WEIGHTS.exists():
            self.weights = str(CUSTOM_WEIGHTS)
            self.trained = True
        else:
            self.weights = FALLBACK_WEIGHTS
            self.trained = False

        self.device = self._pick_device()
        print(f"[detector] loading '{self.weights}' on device '{self.device}'")
        self.model = YOLO(self.weights)
        self.names = self.model.names
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _pick_device() -> str:
        try:
            import torch
            if torch.cuda.is_available():
                return "0"
        except Exception:
            pass
        return "cpu"

    @staticmethod
    def _is_weed(name: str) -> bool:
        return name.strip().lower() == "weed"

    def predict_frame(self, frame, conf: float | None = None) -> list[dict]:
        """Run detection on one BGR frame; return weed boxes only."""
        h, w = frame.shape[:2]
        max_side = max(h, w)
        infer_frame = frame
        if max_side > self.imgsz:
            scale = self.imgsz / max_side
            infer_frame = cv2.resize(frame, (int(w * scale), int(h * scale)))

        results = self.model.predict(
            source=infer_frame,
            conf=conf if conf is not None else self.conf,
            imgsz=self.imgsz,
            device=self.device,
            verbose=False,
        )
        detections = []
        for box in results[0].boxes:
            cls_id = int(box.cls[0])
            name = self.names.get(cls_id, str(cls_id))
            if not self._is_weed(name):
                continue
            score = float(box.conf[0])
            x1, y1, x2, y2 = [float(v) for v in box.xyxy[0]]
            # Normalise against the original frame size.
            ih, iw = infer_frame.shape[:2]
            detections.append({
                "class": name,
                "confidence": round(score, 3),
                "box": {
                    "x": x1 / iw, "y": y1 / ih,
                    "w": (x2 - x1) / iw, "h": (y2 - y1) / ih,
                },
            })
        return detections

    def draw_weeds(self, frame, detections: list[dict]) -> None:
        """Draw red rectangles on a BGR frame."""
        h, w = frame.shape[:2]
        thickness = max(2, round(min(h, w) / 400))
        for det in detections:
            b = det["box"]
            x1 = int(b["x"] * w)
            y1 = int(b["y"] * h)
            x2 = int((b["x"] + b["w"]) * w)
            y2 = int((b["y"] + b["h"]) * h)
            cv2.rectangle(frame, (x1, y1), (x2, y2), WEED_COLOUR_BGR, thickness)

    def process_video(self, video_path: str, conf: float | None = None, detect_every: int = 4) -> dict:
        """Process a video and save an annotated copy with weed boxes."""
        t0 = time.time()
        src = Path(video_path)
        if not src.exists():
            raise FileNotFoundError(f"Video not found: {video_path}")

        cap = cv2.VideoCapture(str(src))
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")

        fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        out_name = f"{uuid.uuid4().hex[:12]}_{src.stem}.mp4"
        out_path = OUTPUT_DIR / out_name
        writer = cv2.VideoWriter(
            str(out_path),
            cv2.VideoWriter_fourcc(*"mp4v"),
            fps,
            (width, height),
        )
        if not writer.isOpened():
            cap.release()
            raise RuntimeError("Could not create output video")

        frame_idx = 0
        total_weeds = 0
        last_detections: list[dict] = []
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            if frame_idx % detect_every == 0:
                last_detections = self.predict_frame(frame, conf=conf)
                total_weeds += len(last_detections)
            self.draw_weeds(frame, last_detections)
            writer.write(frame)
            frame_idx += 1

        cap.release()
        writer.release()

        ms = round((time.time() - t0) * 1000, 1)
        return {
            "output_url": f"/output/{out_name}",
            "output_file": str(out_path),
            "model": os.path.basename(self.weights),
            "trained_on_weeds": self.trained,
            "device": self.device,
            "frames": frame_idx,
            "total_frames": total_frames,
            "weed_boxes": total_weeds,
            "processing_ms": ms,
        }
