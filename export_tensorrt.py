"""
export_tensorrt.py — speed up inference with NVIDIA TensorRT
============================================================
On a machine with an NVIDIA GPU, exporting the trained model to a TensorRT
'.engine' file gives a large latency drop (typically 2-5x faster than plain
PyTorch) because TensorRT fuses layers and runs in FP16/INT8 precision tuned
for that exact GPU.

Run (needs NVIDIA GPU + CUDA + TensorRT installed):
    python export_tensorrt.py

Then point detector.py at models/weed_yolo26.engine (it loads .engine the same
way as .pt). This is the "NVIDIA latest stuff" acceleration path.
"""

from pathlib import Path
from ultralytics import YOLO

BASE = Path(__file__).resolve().parent
WEIGHTS = BASE / "models" / "weed_yolo26.pt"

if not WEIGHTS.exists():
    raise SystemExit("Train first — models/weed_yolo26.pt not found.")

model = YOLO(str(WEIGHTS))
# half=True -> FP16. Add int8=True + a small calib set for even faster INT8.
model.export(format="engine", half=True, imgsz=640, device=0)
print("✅ Exported TensorRT engine next to the .pt file.")
